# FSST ST 1.0.0-prebeta3 — Stability Preview

Checkpoint FSST-STABILITY-PREVIEW-03, 2026-12-21. Isolated add-on, not Stable or a full FSST beta. PreBeta2 archive, package and journal verified against all three stored SHA-256 values.

Local changes: atomic Linux renameat2(RENAME_NOREPLACE) publishing for recovery, update staging and local resumed copies; private staging marker separated from payload to preserve user files named .fsst-incomplete; real process SIGKILL test; reject unsafe transaction locks and invalid journal state; isolate local APT temporary path; structured CLI failures and --version; fail-closed release-check exit 3 with 12 outstanding gates. Fix DEB root permissions 0700 -> 0755, isolate launcher from ambient PYTHONPATH/current directory, normalize timestamps, verify reproducible DEB and extracted launcher. Guardian continues to block APT commit and physical USB writing. No host package mutation.

Local Debian 13 results: 115 PASS / 0 FAIL / 0 SKIP; unprivileged nobody HOME=/nonexistent 114 PASS / 0 FAIL / 1 SKIP (root-only isolated dpkg fixture). Six runtime selftests pass; compileall, shell syntax, Xvfb GUI smoke, double reproducible DEB build, extracted actual launcher in foreign directory with shadow json.py, ZIP CRC and three artifact hashes pass. One old GPG fixture adapted to disjoint signed source/destination policy; old assertions retained. GitHub Actions not run.

Local artifacts (not uploaded to GitHub by this commit):
- Fox_Sage_System_Transformer_ST_1.0_Stability_Preview_Addon.zip — SHA256 6ab8771385a5305790b3b6db4091d5e4092ee1474ca1b206e7f6adace9064313
- fox-sage-system-transformer-preview_1.0.0~prebeta3_all.deb — SHA256 b9fa57ce3b6ff38d8785030b00e9eee29477d5f861be6cf3a5a2afd0624b62c1
- FSST_Tech_Journal_v2.3_Stability_Preview.md — SHA256 cacd3a16ba266badb39ab2fcce018f99ad6187b3039ebbbc723f0355cd1c2177

Blockers: complete ST 0.13.0 primary source archive still unavailable for byte access; real KDE Neon VM, xorriso, QEMU, boot tests, full offline dependency set, system rollback, physical USB and signed release acceptance absent. No Stable release. Next checkpoint FSST-UNIFIED-STABLE-GATE-01: acquire and integrate primary source, preserve all tests, run offline and recovery acceptance in clean KDE Neon VM. Source code and local CI template not yet imported into this public branch.