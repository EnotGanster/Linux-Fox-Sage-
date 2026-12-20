# LFS-TS-023-ADDON — 20.12.2026

Separate experimental Wallpaper Studio companion, not a full LFS release. Base remains LFS 1.6.0a4 / TS22. The full TS22 ZIP was located but could not be materialized; this repository is only a checkpoint mirror and has not been treated as full integrated source.

Delivered separately: Linux_Fox_Sage_TS23_Wallpaper_Addon.zip; SHA-256 87d224f202ab9fd794bd547669b709904918253a4a54e4bac2a0fd37934a0188. Four local-time wallpaper periods, local PNG/JPEG validation and SHA-256, session diagnostics, native KDE CLI invocation without shell, stop on error. Schedule operates while its window is open; no autostart or automatic rollback. Local images are selected by user.

Verified: 10 unit tests with mocked KDE calls, Python compilation, Bash syntax, Tk window smoke in Xvfb, archive integrity. Actual Plasma, prior 199 tests, package builds, ISO and USB not tested. Next: obtain full TS22 ZIP, integrate with existing GUI and asset manifest, use background worker, link Recovery, test actual Plasma 6 offline. Main unchanged.
