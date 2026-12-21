# FSST — ST 1.0.0-prebeta2 Safety & Recovery Edition

Checkpoint FSST-PREBETA2-01, 2026-12-21. Independent add-on; not a full FSST beta.

Local implementation: descriptor-based resumable copy (reject hardlinks and special files); snapshot path overlap rejection; optional HMAC-SHA256 with separate private key; incomplete directory markers and fsync; update manifest prefix and metadata validation; missing HOME graceful handling; Guardian blocks apt-install and physical usb-write; generated APT Valid-Until; integrity scanner, six-check Test Center, recovery journal inspection, GUI busy-close guard. Original 68 tests preserved, 27 new tests.

Local Debian 13 results: 95 PASS / 0 FAIL / 0 SKIP (root); 94 PASS / 0 FAIL / 1 SKIP (nobody, HOME=/nonexistent; isolated dpkg fixture requires root). Compileall, shell syntax, GUI Xvfb smoke, DEB build/extract and Test Center 6/6 pass. No host package changes, physical USB writes, real KDE Neon VM, xorriso or BIOS/UEFI boot test. All beta gates remain closed.

Local artifacts (not attached or uploaded to GitHub by this commit):
- Fox_Sage_System_Transformer_ST_1.0_PreBeta2_Safety_Recovery_Addon.zip — SHA256 9aff3ee303180ece08c84df2429c18edcd18f94dfa3f8150b36dbb2c4165d5da
- fox-sage-system-transformer-preview_1.0.0~prebeta2_all.deb — SHA256 651d0784bc6acf00ee6de11b857ca7867a95acfe8fc3351e411b1204c6b8da40
- FSST_Tech_Journal_v2.2_PreBeta2.md — SHA256 9cdc6c35a90e770783d810b45a8ad6a1081b5439e03b549d678b3dabbbd7bd7b

Source code and CI workflow are prepared in the local archive, not imported into this public branch yet. Next: import verified sources, run CI, acquire complete ST 0.13.0 primary source, integrate and test offline on clean KDE Neon with validated recovery. Never declare a stable release from fixture tests.