# Digitalwrt X28 Flasher — DU edition

This branch presents the application as **Digitalwrt X28 Flasher**, based on X28 Flasher, and adds a read-only **DU USB / COM diagnostics** card to the home screen. It addresses failure modes observed while recovering a ZLT X28 DU unit on Windows: COM numbers changing across power cycles, `USB enumeration ... Operation not supported`, a short preloader window, and a later NAND transfer error despite a successful DA handshake.

Press **Check now** before or after a connection attempt. The card reports MediaTek COM ports by current number and VID/PID, and classifies the most recent job as host USB backend, access denial, preloader timeout, DA reached, or interrupted transfer. It does not force a COM port, install a driver, reset the USB bus, power-cycle the modem, or write flash. A missing COM port in one snapshot does not prove that the modem never appeared.

Press **Watch for 10 minutes** before powering the modem to record COM appearance, disappearance and port-number changes. The worker samples every 100 ms and keeps at most 512 transitions in memory. It stops automatically after ten minutes or when **Stop watch** is pressed. A port visible for less than one sampling interval can still be missed; the recovery connection itself is managed by the existing mtkclient listener.

**Check now** also reports whether the Windows UsbDk service is installed and the bundled libusb DLL can load. This does not prove that the modem can be enumerated or opened. These host checks are cached for ten seconds to avoid repeated driver probes during the watch. **Export report** downloads a JSON summary of those checks, the detected COM numbers and bounded transition history. The report does not include raw command logs or device serial numbers, but review it before sharing because its timestamps and port numbers describe your workstation.

The diagnostic response excludes raw logs, serial numbers, MEID, IMEI and MAC addresses. It is available only through the app's authenticated localhost session. The underlying flasher's backup, identity, confirmation and read-back guards remain in place.

On Windows, the launcher, installer identity, runtime state file and native log use the **Digitalwrt X28 Flasher** name. The runtime state is separate from upstream X28 Flasher, so both apps do not compete for the same `running.json` file. Recovery data under the upstream private directory is left intact.

## Verification

From the repository root:

```bash
python3 -m unittest tests.desktop.test_du_diagnostics tests.desktop.test_gui
node --test tests/frontend/*.test.mjs
node --check tools/x28-flasher/gui/app.mjs
```

These are synthetic tests. A Windows installer and a hardware connection must be tested separately before calling this edition ready for recovery work. Do not retry an interrupted write automatically or change boot selection to compensate for a USB error.
