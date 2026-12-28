# Digitalwrt X28 Flasher 0.9.1

Public Windows x64 installer and portable ZIP, and Linux x86_64 Debian package. Verify each package with the matching `SHA256SUMS-*.txt`. No macOS package is published.

## Changes since 0.9.0

- Read the selected slot's boot-try count from four agreeing `misc` records during USB identification. The no-boot guide now blocks a rootfs write when the count is unreadable or already five or more: the preloader may switch slots at try six, while USB rootfs writes cannot reset `misc`.
- Show that count and the next-boot increment in the desktop app. Enforce the stop in the local backend as well as the frontend.
- Correct USB watch wording: it observes MediaTek **serial ports**. A driverless USB arrival can be missed by that watch, so an empty result is not proof of a damaged preloader.
- Expand the no-boot recovery guide and synthetic tests.

## Hardware boundary

The upstream X28 work reports unacknowledged USB block writes to `misc` and no validated X28 BROM/test-point entry. This release does not claim either path fixed. Proving or developing them requires a suitable non-production unit and live hardware evidence. The owner's working recovered modem was not reset or reflashed.
