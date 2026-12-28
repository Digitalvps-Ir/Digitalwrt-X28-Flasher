"""Read-only USB/COM triage for the DU recovery path.

Never returns a device serial, MEID, IMEI, MAC address, or raw job log.
"""
import re
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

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
        if not (re.fullmatch(r"COM\d+", name, re.I) or re.fullmatch(r"/dev/tty(?:ACM|USB)\d+", name)):
            continue
        pid = getattr(port, "pid", None)
        found.append({"port": name.upper() if name.upper().startswith("COM") else name,
                      "vid": "0E8D", "pid": f"{pid:04X}" if isinstance(pid, int) else "unknown"})
    return sorted(found, key=lambda item: (0, int(item["port"][3:])) if item["port"].startswith("COM")
                  else (1, item["port"]))


def classify(lines):
    """Classify the stage reached; later DA progress wins over an earlier scan error."""
    text = "\n".join(str(line) for line in lines[-300:]).lower()
    da_pos = max((text.rfind(marker) for marker in ("successfully booted", "stage 2", "da uploaded", "download agent connected")), default=-1)
    transfer_pos = max((text.rfind(marker) for marker in ("pipe error", "short read")), default=-1)
    if transfer_pos > da_pos:
        return {"stage": "transfer", "code": "TRANSFER_INTERRUPTED", "advice": "A transfer stopped after connection. Preserve the run log and verify completed chunks before any write or retry."}
    gpt = re.search(r"(?:gpt|partition table)[^\n]{0,100}(?:error|failed|not found|unsupported|invalid)", text)
    if da_pos >= 0 and gpt and gpt.start() > da_pos:
        return {"stage": "nand", "code": "NAND_TABLE_UNAVAILABLE", "advice": "The download agent was reached; a partition-table read failed afterward. Keep this connection and inspect the named-partition read path. Do not treat this as a handshake or driver failure."}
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


def host_snapshot():
    """Check Windows USB prerequisites without opening a device or returning IDs."""
    if sys.platform != "win32":
        return {"usbdk": "not-applicable", "libusb": "not-applicable"}
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Services\UsbDk") as key:
            usbdk = "disabled" if winreg.QueryValueEx(key, "Start")[0] == 4 else "installed"
    except FileNotFoundError:
        usbdk = "missing"
    except OSError:
        usbdk = "unknown"
    try:
        import mtkclient
        import usb.backend.libusb1
        bundled = Path(mtkclient.__file__).resolve().parent / "Windows" / "libusb-1.0.dll"
        library = str(bundled) if bundled.is_file() else "libusb-1.0.dll"
        libusb = "available" if usb.backend.libusb1.get_backend(find_library=lambda _: library) is not None else "missing"
    except (ImportError, OSError):
        libusb = "unknown"
    return {"usbdk": usbdk, "libusb": libusb}


class HostProbe:
    """Cache the slower driver check while the COM watch is polled."""

    def __init__(self, probe=host_snapshot, ttl=10):
        self.probe, self.ttl = probe, ttl
        self.value, self.checked = None, 0
        self.lock = threading.Lock()

    def get(self):
        with self.lock:
            if self.value is None or time.monotonic() - self.checked >= self.ttl:
                self.value = self.probe()
                self.checked = time.monotonic()
            return dict(self.value)


class PortMonitor:
    """Bounded, read-only COM transition recorder; no fixed port or device writes."""

    def __init__(self, scan=ports_snapshot, interval=0.1, duration=600):
        self.scan, self.interval, self.duration = scan, interval, duration
        self.lock = threading.Lock()
        self.stop_event = threading.Event()
        self.active = False
        self.events = []
        self.current = []
        self.started = None
        self.thread = None
        self.last_single = None
        self.last_single_at = 0
        self.samples = 0
        self.scan_errors = 0
        self.saw_port = False
        self.ended = None

    def sample_once(self, now=None, clock=None):
        now = now or datetime.now(timezone.utc).isoformat(timespec="milliseconds")
        clock = time.monotonic() if clock is None else clock
        try:
            found = self.scan()
        except (OSError, ValueError):
            found = None
        with self.lock:
            self.samples += 1
            if found is None:
                self.scan_errors += 1
                self.events.append({"at": now, "kind": "scan-error", "ports": []})
            elif found != self.current:
                self.current = found
                event = {"at": now, "kind": "changed", "ports": found}
                # The COM number may change during one boot. This is only a
                # possible transition, not proof that two ports are one board.
                if (len(found) == 1 and self.last_single and
                        found[0]["port"] != self.last_single["port"] and
                        clock - self.last_single_at <= 15):
                    event["kind"] = "possible-renumber"
                    event["previous_port"] = self.last_single["port"]
                self.events.append(event)
            if found is not None:
                self.saw_port = self.saw_port or bool(found)
                if len(found) == 1:
                    self.last_single, self.last_single_at = found[0], clock
                elif len(found) > 1:
                    self.last_single = None
            self.events = self.events[-512:]

    def start(self):
        with self.lock:
            if self.active:
                return
            self.active, self.events, self.current = True, [], []
            self.last_single, self.last_single_at = None, 0
            self.samples, self.scan_errors = 0, 0
            self.saw_port, self.ended = False, None
            self.started = time.monotonic()
            self.stop_event.clear()
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self):
        try:
            self.sample_once()
            while not self.stop_event.wait(self.interval) and time.monotonic() - self.started < self.duration:
                self.sample_once()
        finally:
            with self.lock:
                self.ended = time.monotonic()
                self.active = False

    def stop(self):
        self.stop_event.set()
        if self.thread and self.thread is not threading.current_thread():
            self.thread.join(timeout=max(0.3, self.interval * 2))

    def status(self):
        with self.lock:
            elapsed = max(0, (self.ended or time.monotonic()) - self.started) if self.started is not None else 0
            return {"active": self.active, "ports": list(self.current), "events": list(self.events),
                    "duration_seconds": self.duration, "interval_ms": round(self.interval * 1000),
                    "watched_seconds": round(elapsed), "samples": self.samples, "scan_errors": self.scan_errors,
                    "no_arrival_observed": not self.active and elapsed >= 10 and self.samples > 1 and self.scan_errors == 0 and not self.saw_port}
