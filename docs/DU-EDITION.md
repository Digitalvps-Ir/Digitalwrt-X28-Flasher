# X28 DU diagnostics edition

This branch adds a read-only **DU USB / COM diagnostics** card to the flasher home screen. It addresses failure modes observed while recovering a ZLT X28 DU unit on Windows: COM numbers changing across power cycles, `USB enumeration ... Operation not supported`, a short preloader window, and a later NAND transfer error despite a successful DA handshake.

Press **Check now** before or after a connection attempt. The card reports MediaTek COM ports by current number and VID/PID, and classifies the most recent job as host USB backend, access denial, preloader timeout, DA reached, or interrupted transfer. It does not force a COM port, install a driver, reset the USB bus, power-cycle the modem, or write flash. A missing COM port in one snapshot does not prove that the modem never appeared.

The diagnostic response excludes raw logs, serial numbers, MEID, IMEI and MAC addresses. It is available only through the app's authenticated localhost session. The underlying flasher's backup, identity, confirmation and read-back guards remain in place.

## Verification

From the repository root:

```bash
python3 -m unittest tests.desktop.test_du_diagnostics tests.desktop.test_gui
node --test tests/frontend/*.test.mjs
node --check tools/x28-flasher/gui/app.mjs
```

These are synthetic tests. A Windows installer and a hardware connection must be tested separately before calling this edition ready for recovery work. Do not retry an interrupted write automatically or change boot selection to compensate for a USB error.
