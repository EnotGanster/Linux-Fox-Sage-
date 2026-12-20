# Linux Fox Sage 1.6.0 Alpha 1 / Theme Studio 0.18
20.12.2026 — LFS-CP-015 / TS-18.

The two supplied ZIPs were recovered and integrated locally. This branch records the integration decisions and the core patch reference; the complete merged source and binary packages are delivered in the conversation ZIP, not yet mirrored in this repository. Do not merge the earlier independent PySide6 prototype into this Tkinter integration.

Input SHA-256:
- LFS 1.5.0 RC1: 555a99faa6f517507b21a5f4735a967ea782855e405b305729ea2a3f72806935
- TS 0.17: 52516042fd801219952dd9a284be1926d9a1ab280701941328b2a8b713c93664
Output: Linux_Fox_Sage_1.6.0_Alpha1_TS18.zip
SHA-256: e742ae068b348756a640859ebd91365d797ecf74a4eadd6bcb3ecfc0c95e1115

Actual tests: 173 unittest passed as non-root under Xvfb; 2 GUI smoke scripts passed, including a mocked installer worker; compileall, bash syntax, offline per-user install/uninstall in isolated HOME passed. DEB 1.6.0~alpha1 and unsigned Arch 1.6.0a1-1 built and inspected. RPM not built. Full original source trees, documentation, test logs and both journals preserved in the downloadable archive.

Core changes: original Tkinter Theme Studio copied to src/theme_studio; main window launcher and contextual help; isolated interpreter invocation shared by Konsole, fallback worker and restore command; own marked panels, widgets checked before changes, no original panels deleted, version-specific panel settings. Existing main application and TS profile formats remain distinct. The integration files here document the key code changes, not a standalone release.

Limitations: no real KDE session, Plasma D-Bus/rollback/visual verification, multi-monitor unsupported for panel changes, full WhiteSur/Sumac not bundled, system dependencies not automatically installed by Theme Studio, no live SDDM modification, no real ISO or physical USB verification. Existing ISO overlay handoff preserved, automatic injection not implemented. Do not label stable.

Next: import full ZIP source (without old binaries) into a dedicated branch, run CI with Xvfb as non-root, run KDE 6 Wayland and KDE 5 X11 VM snapshots before promoting. KDE API: https://develop.kde.org/docs/plasma/scripting/api/
