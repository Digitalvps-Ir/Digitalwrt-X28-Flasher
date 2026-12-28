# Digitalwrt X28 Flasher 0.10.0

Public Windows x64 installer and portable ZIP, and Linux x86_64 Debian package. Verify each package with the matching `SHA256SUMS-*.txt`. No macOS package is published.

## Changes since 0.9.1

- Add an in-app failure matrix for a modem that powers on but does not boot. It separates host enumeration, handshake, DA, NAND, boot-record, absent preloader transport and interrupted-write cases, with their evidence limits.
- Warn that a complete backup captured after failure may contain the broken rootfs. Integrity checks prove the capture, not bootability.
- Add a local, read-only uncertain-write classifier for `misc` and A/B rootfs captures. It compares exact-size original, candidate and fresh read-back bytes, and identifies mixed or invalid `misc` records without treating a missing DA acknowledgement as success.
- Document the owner's historical rootfs recovery accurately: a timed-out write acknowledgement was followed by an independent complete read-back matching the candidate and then a successful boot. This does not validate USB `misc` writing.

## Remaining hardware proof

No source examined establishes an X28-specific BROM/test-point procedure or an acknowledged USB `misc` write. The app does not execute either as a normal recovery path. The owner's working recovered modem was not reset, connected over USB or reflashed for this release.
