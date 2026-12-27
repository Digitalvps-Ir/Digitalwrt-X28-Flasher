# Digitalwrt X28 Flasher 0.6.1

This maintenance release provides a Windows x64 installer and portable ZIP and a Linux x86_64 Debian package. macOS is not part of this release.

Download packages and the matching SHA-256 files from the [release page](https://github.com/Digitalvps-Ir/Digitalwrt-X28-Flasher/releases/tag/v0.6.1). Verify the download before running it. Keep the portable Windows `_internal` folder beside `Digitalwrt X28 Flasher.exe`.

## Changes since 0.6.0

- Retry a bounded preloader search when USB opens but the four-byte handshake fails or raises an error. The failed host handle is released without resetting the modem. NAND writes are never retried by this change.
- Honor the selected USB polling profile for the whole connection attempt even if the environment specifies a different value. Profiles control the search delay; they cannot guarantee a subsecond Windows USB enumeration.
- Remove temporary read-piece files on both success and failure. A partial read still returns only complete pieces and is not accepted as a valid backup.
- Record the earlier X28 DU recovery as [historical operational evidence](DU-RECOVERY-EVIDENCE.md) with its limits.

Release acceptance requires successful Windows and Linux CI builds, unit and frontend tests, frozen-app self-tests, GUI and HTTPS smoke tests, installed-app smoke tests and matching downloaded asset checksums. The owner's recovered modem is working and was **not reset or reflashed** for this release. These software tests do not guarantee compatibility with every physical unit or replace a verified unit-specific backup before writing.

The program is derived from [mralinp/X28 Flasher](https://github.com/mralinp/x28-flasher) under GPL-3.0. Bundled third-party components retain their own provenance; this license does not itself grant rights in vendor firmware or device-specific backups. Do not publish modem dumps, credentials, IMEI, serial numbers or diagnostic logs without reviewing them.
