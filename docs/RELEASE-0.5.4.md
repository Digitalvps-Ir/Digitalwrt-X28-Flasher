# Digitalwrt X28 Flasher 0.5.4

This edition publishes Windows x64 (installer and portable ZIP) and Linux x86_64 (Debian package) for the ZLT X28 DU. macOS is not part of this release.

Download packages and the matching `SHA256SUMS-windows-x64.txt` or `SHA256SUMS-linux-x86_64.txt` from the [release page](https://github.com/Digitalvps-Ir/Digitalwrt-X28-Flasher/releases/tag/v0.5.4). Verify a package's SHA-256 before opening it. Keep the portable Windows `_internal` folder beside `Digitalwrt X28 Flasher.exe`.

The DU connection path arms its USB listener before the power-on prompt and searches by MediaTek VID/PID on each scan rather than retaining a COM number. The app provides bounded COM transition diagnostics, backup, guarded write and read-back verification workflows.

Release acceptance requires successful Windows and Linux CI builds, frozen-app self-tests, GUI and HTTPS smoke tests, Windows installer smoke test, Debian installed-app smoke test, and matching GitHub asset checksums. These tests do not guarantee a connection to every X28 DU or replace a verified backup from the physical unit before writing.

The program is derived from [mralinp/X28 Flasher](https://github.com/mralinp/x28-flasher) under GPL-3.0. The bundled MediaTek download agent and other third-party components have their own provenance; the project GPL does not itself grant rights in vendor firmware or device-specific backups. Do not publish modem dumps, credentials, IMEI, serial numbers or diagnostic logs without reviewing them.
