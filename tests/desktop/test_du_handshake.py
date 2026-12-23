"""Synthetic timing checks. No modem is accessed and no firmware is written."""
import types
import unittest
from unittest.mock import patch

from tests import TOOLS  # noqa: F401
import du_fast_handshake


class HandshakeTests(unittest.TestCase):
    def test_auto_profile_starts_at_ten_ms_and_backs_off(self):
        self.assertEqual(du_fast_handshake.poll_seconds("auto", 0), 0.01)
        self.assertEqual(du_fast_handshake.poll_seconds("auto", 60), 0.025)
        self.assertEqual(du_fast_handshake.poll_seconds("50", 0), 0.05)

    def test_rejects_unreviewed_poll_interval(self):
        with self.assertRaises(ValueError):
            du_fast_handshake.selected_profile("1")

    def test_short_poll_uses_mtkclient_search_and_handshake(self):
        attempts = []
        port = types.SimpleNamespace(cdc=types.SimpleNamespace(connected=False, connect=lambda: attempts.append(1) or len(attempts) == 2),
                                     run_handshake=lambda: True, info=lambda _: None,
                                     warning=lambda _: None, debug=lambda _: None)
        du_fast_handshake.install(port, "10")
        with patch.dict("os.environ", {"X28_USB_POLL_MS": "10"}), patch.object(du_fast_handshake.time, "sleep") as sleep:
            self.assertTrue(port.handshake(maxtries=3))
        self.assertEqual(attempts, [1, 1])
        sleep.assert_called_once_with(0.01)

    def test_persistent_backend_error_is_throttled(self):
        warnings = []
        def broken():
            raise OSError("Operation not supported")
        port = types.SimpleNamespace(cdc=types.SimpleNamespace(connected=False, connect=broken),
                                     run_handshake=lambda: True, info=lambda _: None,
                                     warning=warnings.append, debug=lambda _: None)
        du_fast_handshake.install(port, "10")
        with patch.dict("os.environ", {"X28_USB_POLL_MS": "10"}), patch.object(du_fast_handshake.time, "sleep") as sleep:
            self.assertFalse(port.handshake(maxtries=22))
        self.assertEqual(len(warnings), 1)
        self.assertEqual(sleep.call_args.args, (0.05,))


if __name__ == "__main__":
    unittest.main()
