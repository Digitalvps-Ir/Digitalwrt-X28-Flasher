# Digitalwrt X28 Flasher — DU edition

This branch presents the application as **Digitalwrt X28 Flasher**, based on X28 Flasher, and adds a read-only **DU USB / COM diagnostics** card to the home screen. It addresses failure modes observed while recovering a ZLT X28 DU unit on Windows: COM numbers changing across power cycles, `USB enumeration ... Operation not supported`, a short preloader window, and a later NAND transfer error despite a successful DA handshake.

The desktop shell uses Digitalwrt branding across the header, navigation and recovery screens. **Overview** places device identification and USB diagnostics first; the other screens follow the backup, image, flash and verification workflow. The original project's credit and GPL notice are available under **About & credits** and in the package license.

Press **Check now** before or after a connection attempt. The card reports MediaTek COM ports by current number and VID/PID, and classifies the most recent job as host USB backend, access denial, preloader timeout, DA reached, or interrupted transfer. It does not force a COM port, install a driver, reset the USB bus, power-cycle the modem, or write flash. A missing COM port in one snapshot does not prove that the modem never appeared.

Press **Watch for 10 minutes** before powering the modem to record COM appearance, disappearance and port-number changes. The worker samples every 100 ms and keeps at most 512 transitions in memory. It stops automatically after ten minutes or when **Stop watch** is pressed. A port visible for less than one sampling interval can still be missed; the recovery connection itself is managed by the existing mtkclient listener.
If one MediaTek COM port disappears and another appears within 15 seconds, the report marks a **possible COM change** such as COM1 → COM12. The timing alone cannot prove both ports belong to the same physical device. The connection itself selects by MediaTek USB VID/PID on each search and never reuses a saved COM number.

For a new connection, the app now starts this watch automatically, waits ten seconds with modem power off, and starts the mtkclient session **before** showing the power-on instruction. The power-on screen appears only after the session prints its armed marker. The DU session replaces mtkclient's 300 ms idle gap between USB searches with **Auto** (10 ms for the first minute, then 25 ms), or a selectable fixed 10, 20 or 50 ms delay. This is a polling delay, not a bound on Windows enumeration or a promise of handshake completion. Keep the USB data cable connected and use stable modem power; a failed write is never retried automatically.

**Check now** also reports whether the Windows UsbDk service is installed and the bundled libusb DLL can load. This does not prove that the modem can be enumerated or opened. These host checks are cached for ten seconds to avoid repeated driver probes during the watch. **Export report** downloads a JSON summary of those checks, the detected COM numbers and bounded transition history. The report does not include raw command logs or device serial numbers, but review it before sharing because its timestamps and port numbers describe your workstation.

The diagnostic response excludes raw logs, serial numbers, MEID, IMEI and MAC addresses. It is available only through the app's authenticated localhost session. The underlying flasher's backup, identity, confirmation and read-back guards remain in place.

The **Guided recovery** card uses the current session and stage classification to suggest one next step. It distinguishes a DA-stage success followed by a GPT/partition-table read failure from a USB handshake failure. A disconnected device identity is marked as a previous observation, and starting a new USB session clears it. After Identify or Backup the page no longer tells the user to power-cycle while the USB session is healthy. This avoids unnecessary repeated connection attempts; it does not shorten NAND read/write time or remove any confirmation.

For a DU variant whose boot chain differs from the original reference unit, a rootfs A/B image flash derives its boot-chain guards from that unit's complete verified backup. It accepts only an image built from that same backup, with matching `built-from.json`; a generic release download is refused. Both boot-chain copies must match and the kernel must be `4.19.205`. Stock Root access on slot B now also accepts a complete verified backup and derives its neighbour guards from that unit; the quick five-partition snapshot still uses reference-unit guards. The local image builder's container is tested in CI because it is required for this path.

The main **Boot slots** screen changes `misc` over SSH on a running modem. It validates all four records, backs up the whole partition, checks the backup still matches the status read, and verifies each copy after writing. This route does not pin the boot chain to the reference unit. The separate low-level USB `misc_entry.py` also derives per-unit guards, but the USB write route remains experimental because its block writes have not been accepted on hardware; it is not the normal Boot slots path and this release does not claim hardware acceptance for it.

**No-boot recovery:** Identify and back up over USB without a running OS. The guided flash form reads the stored boot selection and selected slot's try count from the current USB session and locks its target to that slot. It requires fewer than five recorded tries, a complete verified backup of the same unit and the existing image, DA, chain and read-back guards. This is a rootfs write only; the boot selector and tries stay unchanged. A five-partition snapshot is never a full-backup substitute. If the stored selection or try count is ambiguous, or USB/DA cannot reach NAND, the guided flow stops. A BROM/test-point procedure and USB `misc` write are not hardware validated.

On Windows, the launcher, installer identity, runtime state file and native log use the **Digitalwrt X28 Flasher** name. The runtime state is separate from upstream X28 Flasher, so both apps do not compete for the same `running.json` file. Recovery data under the upstream private directory is left intact.
The GUI's saved loader preference also uses a separate config file. A fresh DU launch therefore selects its bundled DA instead of an old path into the upstream app installation.

## Verification

From the repository root:

```bash
python3 -m unittest tests.desktop.test_du_diagnostics tests.desktop.test_gui
node --test tests/frontend/*.test.mjs
node --check tools/x28-flasher/gui/app.mjs
```

These are synthetic tests. Windows and Linux installed-app smoke tests validate the packages; the earlier successful X28 DU repair is documented in [recovery evidence](DU-RECOVERY-EVIDENCE.md). Do not reset a working unit just to repeat that repair. A new unit's hardware result is still unknown until its normal guarded recovery workflow is performed. Do not retry an interrupted write automatically or change boot selection to compensate for a USB error.
