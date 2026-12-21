# FSST — Unified Recovery Alpha 1
2026-12-21. Checkpoint FSST-UNIFIED-RECOVERY-ALPHA-01.
Ten user-uploaded archives passed ZIP CRC. Actual ST 0.10.0 base and PreBeta1 source co-packaged; all earlier preview Python paths and tests preserved in PreBeta1. Full ST 0.13.0 and PreBeta2/3 still absent. Unified CLI next, suite-version, GUI recovery navigation, single DEB, fail-closed live APT/USB/KDE restore, missing HOME handling, private APT temp path, busy-close guard. Separate transaction namespaces and data formats remain.
Debian 13: 120 base + 104 legacy + 77 preview/integration + 14 intake = 315 pass, 0 fail, 1 skip (PySide6 missing). 9 new tests. Tk Xvfb smoke main/recovery passed as nobody; DEB build/extract and isolated Python entrypoint smoke passed. No real KDE Neon, host APT installation, physical USB, real xorriso, BIOS/UEFI boot or live rollback. Stable blocked. 47 previously recorded PreBeta2/3 tests unavailable; do not confuse with new tests.
Local artifacts, not uploaded source:
- Fox_Sage_System_Transformer_ST_1.0_Unified_Recovery_Alpha1_Source.zip SHA256 34fe6331a088a8e7f8a817ad1cd40c1b696eb715d3a986b3071a1c50791247e1
- fox-sage-system-transformer_1.0.0~unifiedalpha1_all.deb SHA256 816f8e329dc98a53b78c72ad370ec58bb357b0615006a15ae66fe795eec74464
- FSST_Tech_Journal_v2.5_Unified_Recovery.md SHA256 3cd5b63dec3fe6ab6f70f3d2bd713b4657df344c8381b657b3ef899275d068ce
Next: restore missing safety/recovery hardening from documented checkpoints; integrate transaction interfaces and perform clean KDE Neon offline acceptance. Main unchanged.