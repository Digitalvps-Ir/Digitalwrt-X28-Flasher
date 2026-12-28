# Digitalwrt X28 Flasher 0.10.1

Public Windows x64 installer and portable ZIP, and Linux x86_64 Debian package. Verify each package with the matching `SHA256SUMS-*.txt`. No macOS package is published.

## Changes since 0.10.0

- Add an offline, repeatable X28 recovery-route simulator. It distinguishes simulated MediaTek Preloader `0e8d:2000` enumeration from BROM `0e8d:0003`; a Reset-button instruction or a USB name alone is not treated as proof of BROM access.
- Exercise the guarded `misc` session engine with a synthetic 1 MiB four-copy boot record and a fake Download Agent: acknowledged write, complete data without acknowledgement, unchanged data, partial record and corrupt read-back. Uncertain outcomes stop after one write attempt without automatic retry or reboot.
- Document the simulation command and its evidence boundary in the no-boot recovery guide.

## Verification and limits

Run `python3 tools/recovery/simulate_hardware_routes.py --scenario all` from the source checkout. The simulator makes no USB, SSH, NAND or GPIO calls and marks all results as simulated. These tests establish software behavior, not an X28 DU BROM/test-point procedure or a working USB `misc` writer. Neither route is enabled as a normal recovery path. The owner's recovered production modem was not reset, connected over USB or reflashed for this release.
