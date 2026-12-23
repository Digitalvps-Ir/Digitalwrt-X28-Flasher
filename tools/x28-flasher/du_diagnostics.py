"""Read-only USB/COM triage for the DU recovery path.

Never returns a device serial, MEID, IMEI, MAC address, or raw job log.
"""
import re
import sys

MTK_VENDOR = 0x0E8D


def ports_snapshot(comports=None):
    if comports is None:
        try:
            from serial.tools.list_ports import comports
        except ImportError:
            return []
    found = []
    for port in comports():
        if getattr(port, "vid", None) != MTK_VENDOR:
            continue
        name = str(getattr(port, "device", ""))
        # Do not let a driver supplied string become HTML or a log disclosure.
        if not re.fullmatch(r"COM\d+", name, re.I):
            continue
        pid = getattr(port, "pid", None)
        found.append({"port": name.upper(), "vid": "0E8D", "pid": f"{pid:04X}" if isinstance(pid, int) else "unknown"})
    return sorted(found, key=lambda item: int(item["port"][3:]))


def classify(lines):
    """Classify the stage reached; later DA progress wins over an earlier scan error."""
    text = "\n".join(str(line) for line in lines[-300:]).lower()
    da_pos = max((text.rfind(marker) for marker in ("successfully booted", "stage 2", "da uploaded", "download agent connected")), default=-1)
    transfer_pos = max((text.rfind(marker) for marker in ("pipe error", "short read")), default=-1)
    if transfer_pos > da_pos:
        return {"stage": "transfer", "code": "TRANSFER_INTERRUPTED", "advice": "A transfer stopped after connection. Preserve the run log and verify completed chunks before any write or retry."}
    if da_pos >= 0:
        return {"stage": "da", "code": "DA_REACHED", "advice": "The USB handshake reached the download agent. Check the exact NAND command and its read-back result before changing drivers."}
    if "usb enumeration" in text and ("operation not supported" in text or "not supported" in text):
        return {"stage": "host", "code": "USB_BACKEND", "advice": "Windows found a USB backend problem. Check the installed UsbDk/libusb versions and a direct USB data cable; a different COM number alone does not repair this."}
    if "access is denied" in text or "permission denied" in text:
        return {"stage": "host", "code": "ACCESS_DENIED", "advice": "The host cannot open the device. Close competing serial/USB tools and inspect driver access before another power cycle."}
    if "handshake failed" in text or "preloader" in text and "timeout" in text:
        return {"stage": "preloader", "code": "HANDSHAKE_TIMEOUT", "advice": "Start the listener before powering the modem; check the data cable, stable power, and USB arrival timing. Do not select a fixed COM number."}
    return {"stage": "unknown", "code": "NO_FAILURE_CLASSIFIED", "advice": "No known failure is present in the current job. Run a read-only Connect or backup and inspect its exact result."}


def snapshot(lines=(), comports=None):
    return {"platform": sys.platform, "ports": ports_snapshot(comports), "result": classify(list(lines)),
            "note": "Read-only snapshot. A transient preloader port may disappear before this scan; the USB session listener must already be running."}
