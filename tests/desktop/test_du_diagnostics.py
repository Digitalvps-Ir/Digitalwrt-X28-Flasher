"""Synthetic, read-only DU diagnostics tests; never touch a real USB device."""
import types
import time
import unittest

from tests import TOOLS  # noqa: F401 - adds the application modules to sys.path
import du_diagnostics


class DiagnosticsTests(unittest.TestCase):
    def test_host_probe_is_cached_without_identifiers(self):
        calls = []
        probe = du_diagnostics.HostProbe(probe=lambda: calls.append(1) or {"usbdk": "installed", "libusb": "available"}, ttl=60)
        first = probe.get()
        first["usbdk"] = "tampered"
        self.assertEqual(probe.get(), {"usbdk": "installed", "libusb": "available"})
        self.assertEqual(len(calls), 1)

    def test_monitor_records_changes_without_identifiers(self):
        states = [[], [{"port": "COM8", "vid": "0E8D", "pid": "2000"}], []]
        monitor = du_diagnostics.PortMonitor(scan=lambda: states.pop(0), interval=0.1)
        for at in ("2026-12-24T00:00:00Z", "2026-12-24T00:00:01Z", "2026-12-24T00:00:02Z"):
            monitor.sample_once(at)
        result = monitor.status()
        self.assertEqual([event["ports"] for event in result["events"]], [[{"port": "COM8", "vid": "0E8D", "pid": "2000"}], []])
        self.assertEqual(result["interval_ms"], 100)

    def test_com_change_and_private_serial_redacted(self):
        ports = [
            types.SimpleNamespace(device="COM11", vid=0x0E8D, pid=0x2000, serial_number="PRIVATE"),
            types.SimpleNamespace(device="COM6", vid=0x0E8D, pid=0x2001, serial_number="PRIVATE"),
            types.SimpleNamespace(device="COM3", vid=0x1234, pid=0x5678),
            types.SimpleNamespace(device="/dev/tty0", vid=0x0E8D, pid=0x2000),
        ]
        result = du_diagnostics.snapshot([], lambda: ports)
        self.assertEqual([port["port"] for port in result["ports"]], ["COM6", "COM11"])
        self.assertNotIn("PRIVATE", str(result))

    def test_linux_mediatek_ports_are_seen_without_serial_numbers(self):
        ports = [types.SimpleNamespace(device='/dev/ttyACM0', vid=0x0E8D, pid=0x2000, serial_number='SECRET'),
                 types.SimpleNamespace(device='/dev/ttyUSB1', vid=0x0E8D, pid=0x2001, serial_number='SECRET'),
                 types.SimpleNamespace(device='/dev/ttyACM2', vid=0x1234, pid=0x5678)]
        result = du_diagnostics.ports_snapshot(lambda: ports)
        self.assertEqual([port['port'] for port in result], ['/dev/ttyACM0', '/dev/ttyUSB1'])
        self.assertNotIn('SECRET', str(result))

    def test_no_arrival_requires_a_real_watch_without_scan_errors(self):
        monitor = du_diagnostics.PortMonitor(scan=lambda: [])
        monitor.started = time.monotonic() - 11
        monitor.ended = time.monotonic()
        monitor.samples = 2
        self.assertTrue(monitor.status()['no_arrival_observed'])
        monitor.scan_errors = 1
        self.assertFalse(monitor.status()['no_arrival_observed'])
        monitor.scan_errors = 0
        monitor.saw_port = True
        self.assertFalse(monitor.status()['no_arrival_observed'])

    def test_com_renumbering_across_disconnect_is_recorded(self):
        states = [[{"port": "COM1", "vid": "0E8D", "pid": "2000"}], [],
                  [{"port": "COM12", "vid": "0E8D", "pid": "2001"}]]
        monitor = du_diagnostics.PortMonitor(scan=lambda: states.pop(0))
        for clock in (100, 101, 102):
            monitor.sample_once(clock=clock)
        event = monitor.status()["events"][-1]
        self.assertEqual((event["kind"], event["previous_port"], event["ports"][0]["port"]),
                         ("possible-renumber", "COM1", "COM12"))

    def test_com_change_after_long_gap_is_not_misattributed(self):
        states = [[{"port": "COM8", "vid": "0E8D", "pid": "2000"}], [],
                  [{"port": "COM11", "vid": "0E8D", "pid": "2000"}]]
        monitor = du_diagnostics.PortMonitor(scan=lambda: states.pop(0))
        for clock in (100, 101, 120):
            monitor.sample_once(clock=clock)
        self.assertEqual(monitor.status()["events"][-1]["kind"], "changed")

    def test_da_success_overrides_early_enumeration_error(self):
        result = du_diagnostics.classify(["USB enumeration: Operation not supported", "Successfully booted to Download Agent", "stage 2"])
        self.assertEqual(result["code"], "DA_REACHED")
        self.assertEqual(du_diagnostics.classify(["stage 2", "USB pipe error"])["code"], "TRANSFER_INTERRUPTED")
        self.assertEqual(du_diagnostics.classify(["Successfully booted to Download Agent", "stage 2", "GPT read failed"])["code"], "NAND_TABLE_UNAVAILABLE")
        self.assertEqual(du_diagnostics.classify(["GPT read failed", "Successfully booted to Download Agent"])["code"], "DA_REACHED")

    def test_failure_stages(self):
        cases = {
            "USB enumeration: Operation not supported": "USB_BACKEND",
            "Access is denied": "ACCESS_DENIED",
            "Preloader - Status: Handshake failed": "HANDSHAKE_TIMEOUT",
            "USB pipe error during rootfs short read": "TRANSFER_INTERRUPTED",
        }
        for line, expected in cases.items():
            with self.subTest(line=line):
                self.assertEqual(du_diagnostics.classify([line])["code"], expected)


if __name__ == "__main__":
    unittest.main()
