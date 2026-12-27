# Digitalwrt X28 Flasher 0.8.0

Public Windows x64 installer and portable ZIP, and Linux x86_64 Debian package. No macOS package is published. Download the matching `SHA256SUMS-*.txt` and verify the SHA-256 before running a package. Keep the Windows portable `_internal` folder beside the launcher. The Windows installer is currently unsigned.

## Changes since 0.7.0

- Stock SSH access on slot B can take a **complete verified backup from the same unit** and derive its boot-chain, modem-side and readable `boot_a` prefix guards from that backup. The live chip identity, original `rootfs_b` image, rehearsal, typed confirmation and read-back checks remain. The quick five-partition snapshot continues to use reference-unit guards.
- The normal Boot slots route over SSH now checks the full magic and agreement of all four `misc` records, confirms the saved partition still matches the status read before writing, and saves each backup under a unique owner-only filename. It still writes the slot priority bytes last copy first and verifies each copy. Its logic uses the running unit's own record, not a reference boot-chain hash.
- The advanced USB `misc_entry.py` now uses this unit's verified chain when preparing a per-unit spec. Its USB write path is **experimental** and is not used by the normal Boot slots screen: hardware acceptance of that path is still absent.
- Rebuilt the public README with a new vector visual and a full Persian RTL edition in `README.fa.md`. Updated the usage and DU guides to separate the SSH and USB `misc` routes.

Acceptance includes unit and frontend tests, the firmware-tools container build, Windows and Linux package builds, frozen-app tests, installed-app smoke tests and independently checked release checksums. The owner's recovered X28 DU was **not reset, reflashed or used for this release test**. Software and CI acceptance do not prove compatibility with every physical unit or the experimental USB `misc` route. A failed identity or compatibility check remains a stop.

Digitalwrt X28 Flasher is derived from [mralinp/X28 Flasher](https://github.com/mralinp/x28-flasher) under GPL-3.0. Bundled third-party components keep their own notices. Do not publish modem dumps, credentials, IMEI, serial numbers or diagnostic logs without reviewing them.
