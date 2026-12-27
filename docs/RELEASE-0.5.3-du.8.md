# Digitalwrt X28 Flasher 0.5.3-du.8

Windows x64 portable build for the ZLT X28 DU. Download the ZIP and `SHA256SUMS.txt` from the [release page](https://github.com/Digitalvps-Ir/Digitalwrt-X28-Flasher/releases/tag/v0.5.3-du.8), verify the ZIP, extract it, and run `Digitalwrt X28 Flasher.exe`. Keep the `_internal` folder beside the launcher.

## DU changes

- Digitalwrt desktop shell and recovery navigation
- Automatic MediaTek USB VID/PID discovery across COM number changes
- USB host diagnostics and a bounded ten-minute port watch
- A connection listener armed before the power-on instruction
- Selectable preloader search intervals and guarded backup, write and verification flows

## Verified for this publication

- Portable ZIP SHA-256: `f9238749befe42aa2d17ea7ec16436b1bb724d1cdc8e3a301cb9c72a632f40ee`
- `sha256sum -c SHA256SUMS.txt` passed on the stored Windows package
- 48 Python unit tests, 2 frontend tests and JavaScript syntax check passed
- Packaged README, GUI HTML and frontend JavaScript matched the development source byte-for-byte before this release documentation was added

The portable ZIP was assembled before this repository publication and was not rebuilt in this publication step. These checks do not establish hardware acceptance for another X28 unit, prove Windows driver compatibility on every host, or authorize an automatic retry of an interrupted write. Keep unit-specific backups, firmware images, credentials and diagnostic logs out of the repository and public issue attachments. The original X28 Flasher by mralinp remains credited under GPL-3.0.
