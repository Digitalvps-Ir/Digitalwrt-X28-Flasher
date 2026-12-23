"""Synthetic, read-only DU diagnostics tests; never touch a real USB device."""
import types
import unittest

from tests import TOOLS  # noqa: F401 - adds the application modules to sys.path
import du_diagnostics


class DiagnosticsTests(unittest.TestCase):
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

    def test_da_success_overrides_early_enumeration_error(self):
        result = du_diagnostics.classify(["USB enumeration: Operation not supported", "Successfully booted to Download Agent", "stage 2"])
        self.assertEqual(result["code"], "DA_REACHED")
        self.assertEqual(du_diagnostics.classify(["stage 2", "USB pipe error"])["code"], "TRANSFER_INTERRUPTED")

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
