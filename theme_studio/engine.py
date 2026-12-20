"""Theme Studio 0.19.0 experimental user-local appearance engine."""
import argparse
import contextlib
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

CATALOG = json.loads(Path(__file__).with_name("catalog.json").read_text(encoding="utf-8"))
PROFILES = {p["id"]: p for p in CATALOG["profiles"]}
TOOLS = ("git", "plasmashell", "plasma-apply-desktoptheme", "plasma-apply-colorscheme")
CONFIGS = ("kdeglobals", "plasmarc")
def roots():
    home = Path.home()
    return (Path(os.environ.get("XDG_DATA_HOME", home / ".local/share")),
            Path(os.environ.get("XDG_CONFIG_HOME", home / ".config")),
            Path(os.environ.get("XDG_STATE_HOME", home / ".local/state")) / "linux-fox-sage/theme-studio")

def run(*args, cwd=None, timeout=120):
    print(">", " ".join(map(str, args)), flush=True)
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
    return subprocess.run(args, cwd=cwd, env=env, check=True, timeout=timeout,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout

def doctor():
    missing = [x for x in TOOLS if not shutil.which(x)]
    desktop = os.environ.get("XDG_CURRENT_DESKTOP", "")
    session = os.environ.get("XDG_SESSION_TYPE", "")
    version = run("plasmashell", "--version", timeout=15).strip() if shutil.which("plasmashell") else ""
    return {"desktop": desktop, "session": session, "plasma": version,
            "missing": missing, "root": os.geteuid() == 0,
            "ready": not missing and os.geteuid() != 0 and "KDE" in desktop.upper()
            and bool(re.search(r"\b6\.\d+", version)) and bool(os.environ.get("DBUS_SESSION_BUS_ADDRESS"))}

def require_session():
    result = doctor()
    if not result["ready"]:
        raise RuntimeError("Нужен обычный пользователь в активном сеансе KDE Plasma 6: " + str(result))
    return result

def safe_tree(path):
    if not path.is_dir() or path.is_symlink():
        raise ValueError("Invalid theme source: " + str(path))
    for child in path.rglob("*"):
        if child.is_symlink() or not (child.is_file() or child.is_dir()):
            raise ValueError("Unsupported filesystem object: " + str(child))
        if child.is_file() and not (child.suffix.lower() in
                {".svg", ".svgz", ".png", ".jpg", ".jpeg", ".json", ".desktop", ".colors", ".webp"}
                or child.name in {"colors", "plasmarc", "LICENSE", "README", "README.md"}):
            raise ValueError("Unreviewed theme file: " + str(child))

def safe_destination(path, root):
    if not path.is_absolute() or not path.is_relative_to(root):
        raise ValueError("Unsafe destination")
    for candidate in [path, *path.parents]:
        if candidate.is_symlink():
            raise ValueError("Symbolic link in destination: " + str(candidate))
        if candidate == root:
            break
    return path

@contextlib.contextmanager
def locked(state):
    state.mkdir(parents=True, exist_ok=True, mode=0o700)
    with (state / "lock").open("a") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield

def save_manifest(active, manifest):
    tmp = active / "manifest.tmp"
    tmp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(active / "manifest.json")

def stage(profile, work):
    source = CATALOG["sources"][profile["source"]]
    commit = source["commit"]
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("Unpinned source")
    url = "https://github.com/" + source["repo"] + ".git"
    run("git", "init", "-q", str(work))
    run("git", "-c", "core.hooksPath=/dev/null", "fetch", "--depth=1", url, commit, cwd=work, timeout=300)
    run("git", "-c", "core.hooksPath=/dev/null", "checkout", "--detach", "FETCH_HEAD", cwd=work)
    if run("git", "rev-parse", "HEAD", cwd=work).strip() != commit:
        raise RuntimeError("Source commit mismatch")
    style = work / profile["style"]
    color = work / profile["color"]
    safe_tree(style)
    if color.is_symlink() or not color.is_file():
        raise ValueError("Invalid colors")
    return style, color

def restore_locked(data, config, state):
    active = state / "active"
    if not active.exists():
        raise RuntimeError("Нет активной резервной копии")
    manifest = json.loads((active / "manifest.json").read_text(encoding="utf-8"))
    # Fixed destinations derived from the immutable bundled catalog.
    profile = PROFILES[manifest["profile"]]
    style = safe_destination(data / "plasma/desktoptheme" / Path(profile["style"]).name, data)
    color = safe_destination(data / "color-schemes" / Path(profile["color"]).name, data)
    for name in CONFIGS:
        dest = safe_destination(config / name, config)
        backup = active / name
        if manifest["configs"][name]:
            config.mkdir(parents=True, exist_ok=True)
            shutil.copy2(backup, dest)
        elif dest.exists():
            dest.unlink()
    if manifest.get("style_created") and style.exists():
        shutil.rmtree(style)
    if manifest.get("color_created") and color.exists():
        color.unlink()
    shutil.rmtree(active)
    print("Настройки восстановлены. Выйдите из сеанса KDE и войдите снова.", flush=True)

def install(profile_id):
    require_session()
    profile = PROFILES[profile_id]
    data, config, state = roots()
    with locked(state):
        active = state / "active"
        if active.exists():
            raise RuntimeError("Сначала восстановите прежнюю тему.")
        with tempfile.TemporaryDirectory(prefix="lfs-theme-") as temp:
            style, color = stage(profile, Path(temp) / "source")
            style_dest = safe_destination(data / "plasma/desktoptheme" / style.name, data)
            color_dest = safe_destination(data / "color-schemes" / color.name, data)
            if style_dest.exists() or color_dest.exists():
                raise RuntimeError("Тема уже существует; чужие файлы не будут перезаписаны.")
            config_paths = {name: safe_destination(config / name, config) for name in CONFIGS}
            with tempfile.TemporaryDirectory(dir=state, prefix="backup-") as backup_dir:
                backup = Path(backup_dir)
                manifest = {"profile": profile_id, "configs": {}, "style_created": False, "color_created": False}
                for name, path in config_paths.items():
                    manifest["configs"][name] = path.exists()
                    if path.exists():
                        shutil.copy2(path, backup / name)
                save_manifest(backup, manifest)
                shutil.copytree(backup, active)
            try:
                style_dest.parent.mkdir(parents=True, exist_ok=True)
                color_dest.parent.mkdir(parents=True, exist_ok=True)
                manifest["style_created"] = True
                save_manifest(active, manifest)
                shutil.copytree(style, style_dest)
                manifest["color_created"] = True
                save_manifest(active, manifest)
                shutil.copy2(color, color_dest)
                print(run("plasma-apply-desktoptheme", style.name), flush=True)
                print(run("plasma-apply-colorscheme", color.stem), flush=True)
                print("Применены стиль Plasma и цвета. Панели и раскладка сохранены.", flush=True)
            except Exception:
                restore_locked(data, config, state)
                raise

def restore():
    if os.geteuid() == 0:
        raise RuntimeError("Запуск от root запрещён")
    data, config, state = roots()
    with locked(state):
        restore_locked(data, config, state)

def main():
    parser = argparse.ArgumentParser(description="Linux Fox Sage Theme Studio 0.19.0")
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("doctor")
    sub.add_parser("list")
    sub.add_parser("restore")
    p = sub.add_parser("install")
    p.add_argument("profile", choices=PROFILES)
    args = parser.parse_args()
    if args.action == "doctor":
        print(json.dumps(doctor(), ensure_ascii=False, indent=2))
    elif args.action == "list":
        print(json.dumps(list(PROFILES.values()), ensure_ascii=False, indent=2))
    elif args.action == "restore":
        restore()
    else:
        install(args.profile)

if __name__ == "__main__":
    main()
