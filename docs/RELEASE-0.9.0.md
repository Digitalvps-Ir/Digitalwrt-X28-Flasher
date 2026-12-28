# Digitalwrt X28 Flasher 0.9.0

Public Windows x64 installer and portable ZIP, and Linux x86_64 Debian package. Verify each package with the matching `SHA256SUMS-*.txt`. The Windows installer remains unsigned. No macOS package is published.

## Changes since 0.8.3

- Add a guided **OS does not boot** path. USB identification and backup work without SSH, and the guided flash form restricts its target to the stored boot selection read from the current connected unit. It retains the full same-unit backup, image and read-back guards and does not change `misc`.
- Distinguish a completed USB watch with no MediaTek port arrival from a single empty scan. Show Linux MediaTek `/dev/ttyACM*` and `/dev/ttyUSB*` ports as well as changing Windows COM numbers, without displaying device serials.
- Reject a quick five-partition snapshot as a complete rootfs-write backup. Do not offer a legacy partial backup without a recorded chip identity for resume.
- Remove the misleading assumption that slot A always contains OpenWrt and slot B always contains vendor firmware. Correct the bundled DA setup message and add a no-boot decision guide.

## Acceptance boundary

Software and package tests do not establish that a specific damaged X28 exposes its USB preloader or readable NAND. USB `misc` writes and X28 BROM/test-point entry remain without hardware validation and are not part of the guided no-boot write. The owner's working recovered modem was not reset or reflashed for this release.
