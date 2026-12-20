"""Theme Studio: isolated KDE prototype. No root, no downloads, no shell."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import uuid

VERSION = "0.18.0-dev"
REQUIRED = ("org.kde.plasma.kickoff", "org.kde.plasma.appmenu",
            "org.kde.plasma.panelspacer", "org.kde.plasma.systemtray",
            "org.kde.plasma.digitalclock", "org.kde.plasma.icontasks")
MARK = "LinuxFoxSageOwner"
MISSING = "__LFS_UNSET__"

def run(args):
    print("+", " ".join(str(x) for x in args[:4]), flush=True)
    return subprocess.run(args, check=True, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, timeout=40).stdout.strip()

def tool(*names):
    for name in names:
        path = shutil.which(name)
        if path:
            return path
    raise RuntimeError("Не найдена команда: " + "/".join(names))

def state_dir():
    base = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state")
    if not base.is_absolute():
        raise RuntimeError("XDG_STATE_HOME должен быть абсолютным")
    p = base / "linux-fox-sage/theme-studio"
    p.mkdir(mode=0o700, parents=True, exist_ok=True)
    if p.is_symlink() or p.stat().st_uid != os.getuid():
        raise RuntimeError("Небезопасный каталог состояния")
    p.chmod(0o700)
    return p

def save(path, data):
    fd, temp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as out:
            json.dump(data, out, ensure_ascii=False, indent=2)
            out.flush()
            os.fsync(out.fileno())
        os.replace(temp, path)
        dfd = os.open(path.parent, os.O_DIRECTORY)
        try:
            os.fsync(dfd)
        finally:
            os.close(dfd)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)

def evaluate(script):
    output = run([tool("qdbus6", "qdbus-qt6", "qdbus", "qdbus-qt5"),
                  "org.kde.plasmashell", "/PlasmaShell",
                  "org.kde.PlasmaShell.evaluateScript", script])
    if not output.startswith("LFS:"):
        raise RuntimeError("Plasma не вернула проверяемый ответ: " + output[:200])
    return json.loads(output[4:])

SCAN = """
var pp = panels(), old = [];
for (var i=0; i<pp.length; i++) {
  pp[i].currentConfigGroup = ["LinuxFoxSage"];
  old.push({id:pp[i].id, hiding:pp[i].hiding, location:pp[i].location,
            owner:pp[i].readConfig("LinuxFoxSageOwner","")});
}
print("LFS:"+JSON.stringify({panels:old, widgets:knownWidgetTypes,
                            screens:screenCount}));
"""

def preflight():
    if os.geteuid() == 0:
        raise RuntimeError("Запуск от root запрещён")
    if "KDE" not in os.environ.get("XDG_CURRENT_DESKTOP", "").upper():
        raise RuntimeError("Нужен активный сеанс KDE Plasma")
    if not os.environ.get("DBUS_SESSION_BUS_ADDRESS"):
        raise RuntimeError("Не найден пользовательский D-Bus")
    version = run([tool("plasmashell"), "--version"])
    major = next((n for n in ("6", "5") if " " + n + "." in version), None)
    if major is None:
        raise RuntimeError("Поддерживаются только Plasma 5/6")
    reader = tool("kreadconfig" + major)
    writer = tool("kwriteconfig" + major)
    info = evaluate(SCAN)
    if info["screens"] != 1:
        raise RuntimeError("Экспериментальный профиль рассчитан на один экран")
    missing = set(REQUIRED) - set(info["widgets"])
    if missing:
        raise RuntimeError("Отсутствуют виджеты: " + ", ".join(sorted(missing)))
    if any(p["owner"] for p in info["panels"]):
        raise RuntimeError("Найдены ранее созданные панели LFS; сначала восстановите состояние")
    return info, reader, writer, major

def read_key(reader, key):
    return run([reader, "--file", "kwinrc", "--group", "org.kde.kdecoration2",
                "--key", key, "--default", MISSING])

def write_key(writer, key, value):
    args = [writer, "--file", "kwinrc", "--group", "org.kde.kdecoration2",
            "--key", key]
    run(args + (["--delete"] if value == MISSING else [value]))

def reconfigure():
    run([tool("qdbus6", "qdbus-qt6", "qdbus", "qdbus-qt5"),
         "org.kde.KWin", "/KWin", "org.kde.KWin.reconfigure"])

def apply_script(token, major, old):
    # Only static code and JSON-encoded values are interpolated.
    return "var owner="+json.dumps(token)+";var major="+json.dumps(major)+";var old="+json.dumps(old)+""";
function mark(p) {
  p.currentConfigGroup=["LinuxFoxSage"];
  p.writeConfig("LinuxFoxSageOwner",owner);
  if(p.readConfig("LinuxFoxSageOwner","")!==owner) throw Error("mark");
}
function add(p,t) { if(!p.addWidget(t)) throw Error("missing "+t); }
var top=new Panel; mark(top); top.location="top"; top.height=30;
top.hiding="none";
add(top,"org.kde.plasma.kickoff"); add(top,"org.kde.plasma.appmenu");
add(top,"org.kde.plasma.panelspacer"); add(top,"org.kde.plasma.systemtray");
add(top,"org.kde.plasma.digitalclock");
var dock=new Panel; mark(dock); dock.location="bottom"; dock.height=54;
dock.alignment="center"; dock.hiding="none";
dock.minimumLength=280; dock.maximumLength=520; dock.length=420;
if(major==="6" && typeof dock.floating!=="undefined") dock.floating=true;
add(dock,"org.kde.plasma.icontasks");
for(var i=0;i<old.length;i++) {
  var p=panelById(old[i].id);
  if(p && (p.location==="top" || p.location==="bottom")) p.hiding="autohide";
}
print("LFS:"+JSON.stringify({top:top.id,dock:dock.id}));
"""

def undo_script(data):
    return "var owner="+json.dumps(data["token"])+";var old="+json.dumps(data["panels"])+""";
var pp=panels();
for(var i=0;i<pp.length;i++) {
  pp[i].currentConfigGroup=["LinuxFoxSage"];
  if(pp[i].readConfig("LinuxFoxSageOwner","")===owner) pp[i].remove();
}
for(var j=0;j<old.length;j++) {
  var p=panelById(old[j].id);
  if(p && (old[j].location==="top" || old[j].location==="bottom")) p.hiding=old[j].hiding;
}
print("LFS:"+JSON.stringify({ok:true}));
"""

def restore(path, data):
    if os.geteuid() == 0 or "KDE" not in os.environ.get("XDG_CURRENT_DESKTOP","").upper():
        raise RuntimeError("Восстановление выполняется в пользовательском сеансе KDE")
    writer = tool("kwriteconfig"+data["major"])
    errors = []
    try:
        evaluate(undo_script(data))
        actual = evaluate(SCAN)["panels"]
        if any(p["owner"] == data["token"] for p in actual):
            raise RuntimeError("Не все панели удалены")
        by_id = {p["id"]:p for p in actual}
        for p in data["panels"]:
            if p["id"] not in by_id or by_id[p["id"]]["hiding"] != p["hiding"]:
                raise RuntimeError("Исходная панель не восстановлена")
    except Exception as exc:
        errors.append(str(exc))
    try:
        for key, value in data["buttons"].items():
            write_key(writer, key, value)
        reconfigure()
    except Exception as exc:
        errors.append(str(exc))
    if errors:
        raise RuntimeError("Откат неполный, резервная запись сохранена: " + "; ".join(errors))
    path.unlink()
    print("Исходные параметры восстановлены.", flush=True)

def apply(path):
    if path.exists():
        raise RuntimeError("Уже есть активная или незавершённая установка. Выберите восстановление.")
    info, reader, writer, major = preflight()
    data = {"version":VERSION, "token":uuid.uuid4().hex, "major":major,
            "panels":info["panels"],
            "buttons":{k:read_key(reader,k) for k in ("ButtonsOnLeft","ButtonsOnRight")}}
    save(path, data)
    try:
        result = evaluate(apply_script(data["token"], major, data["panels"]))
        actual = evaluate(SCAN)["panels"]
        created = {p["id"] for p in actual if p["owner"] == data["token"]}
        if len(created) != 2 or created != {result["top"],result["dock"]}:
            raise RuntimeError("Не удалось подтвердить создание двух панелей")
        write_key(writer, "ButtonsOnLeft", "XIA")
        write_key(writer, "ButtonsOnRight", "")
        reconfigure()
        if read_key(reader,"ButtonsOnLeft") != "XIA":
            raise RuntimeError("Не удалось подтвердить положение кнопок")
        print("Профиль установлен. Старые панели сохранены в автоскрытии.", flush=True)
    except Exception:
        print("Ошибка установки: выполняется откат.", flush=True)
        restore(path,data)
        raise

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["check","apply","restore"])
    args = parser.parse_args()
    if os.geteuid() == 0:
        parser.error("Не запускайте от root")
    directory = state_dir()
    path = directory / "active.json"
    with open(directory / "operation.lock","a",encoding="utf-8") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if args.action == "check":
            info, _, _, major = preflight()
            print("Plasma", major, "— предварительная проверка пройдена")
        elif args.action == "apply":
            apply(path)
        else:
            if not path.is_file():
                raise RuntimeError("Нет активной резервной записи")
            restore(path,json.loads(path.read_text(encoding="utf-8")))

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("ОШИБКА:", exc, file=sys.stderr, flush=True)
        if isinstance(exc, subprocess.CalledProcessError):
            print(exc.stderr, file=sys.stderr)
        sys.exit(1)
