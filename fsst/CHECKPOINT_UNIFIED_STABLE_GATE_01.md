# FSST — Unified Stable Gate 01 / Intake

2026-12-21. Previous checkpoint FSST-STABILITY-PREVIEW-03. No new full FSST release.

Library metadata confirms the complete ST 0.13.0 source ZIP and ST 1.0 Stability Preview add-on ZIP exist. Raw-byte materialization denied for both and related journals/checksums. Primary source checksum read from library text; add-on checksum recovered from previous GitHub checkpoint. No source integration or previous test rerun possible.

Independent local Source Intake Gate 0.1 implemented: read-only SHA-256, ZIP member path and type validation, duplicate and prefix collision rejection, bounded size, CRC, file metadata change check, JSON report. Exit 0 only means source intake verified; exit 1 rejection; exit 3 missing. Stable approval always false. Requires private immutable input directory. 14 synthetic tests passed, py_compile and ZIP CRC passed. Actual intake exit 3 (both files unavailable). No real KDE, APT commit, USB, ISO or rollback tests.

Local downloadable artifacts (not committed source):
- FSST_Source_Intake_Gate_0.1.zip SHA256 ba7435192cf79c615cd9b798137796c505e3ef5d1b349d3751aeafa4b06a4730
- FSST_Tech_Journal_v2.4_Intake_Supplement.md SHA256 f5d4e747f9708fac598dc06495c4537f2b03e295cc67852915eb4f1e0a2d1111

Required direct uploads:
- Fox_Sage_System_Transformer_ST_0.13.0_Intelligence_Offline_Update_Alpha_Source.zip SHA256 36f0f1bad158d3bc49686ed064ebe5d121af5db6cecfb3ec7a8dc5ce3282e628
- Fox_Sage_System_Transformer_ST_1.0_Stability_Preview_Addon.zip SHA256 6ab8771385a5305790b3b6db4091d5e4092ee1474ca1b206e7f6adace9064313

Next: verify bytes, map conflicts, integrate in new working copy, retain prior tests, run CI and clean KDE Neon offline/recovery/BIOS/UEFI acceptance. Keep Stable blocked; main unchanged.
