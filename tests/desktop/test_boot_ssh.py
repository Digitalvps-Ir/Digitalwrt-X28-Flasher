import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import boot_ssh as b

REC = "0f0000000e000101"  # A first; B good


class R:
    def __init__(self, out, rc=0):
        self.stdout, self.stderr, self.returncode = out, b"", rc


class BootTests(unittest.TestCase):
    def test_windows_package_uses_the_binary_for_password_prompts(self):
        with patch.object(b.sys, 'platform', 'win32'), patch.object(b.sys, 'frozen', True, create=True), \
             patch.object(b.subprocess, 'run', return_value=R(b'')) as run:
            b.ssh(('192.168.0.1', 22), 'true', pw='secret')
        env = run.call_args.kwargs['env']
        self.assertEqual(env['SSH_ASKPASS'], b.sys.executable)
        self.assertEqual((env['X28_ASKPASS'], env['X28_PW']), ('1', 'secret'))
        self.assertNotIn('secret', ' '.join(run.call_args.args[0]))

    def test_boot_order_refuses_a_changed_host_key_before_any_write(self):
        refused = R(b'', 255)
        refused.stderr = b'Host key verification failed.\n'
        with patch.object(b.subprocess, 'run', return_value=refused) as run:
            with self.assertRaisesRegex(b.BootError, 'Host key verification failed'):
                b.set_slot('b', addr='192.168.0.1')
        run.assert_called_once()
        argv = run.call_args.args[0]
        self.assertIn('StrictHostKeyChecking=accept-new', argv)
        self.assertFalse(any(arg.startswith('UserKnownHostsFile=') for arg in argv))
        self.assertEqual(argv[-1], b.READ)

    def test_plan_swaps_only_the_priorities(self):
        self.assertEqual(b.plan(REC, "b").hex(), "0e0000000f")
        self.assertEqual(b.plan("0e0000000f000101", "a").hex(), "0f0000000e")
        self.assertEqual(b.plan("0e0102030f000101", "a").hex(), "0f0102030e")  # tries/success/flag stay

    def test_copies_that_differ_or_tie_are_refused(self):
        with self.assertRaises(b.BootError):
            b.parse("\n".join([b.MAGIC.hex() + REC] * 3 + [b.MAGIC.hex() + "0e0000000f000101"]))
        with self.assertRaisesRegex(b.BootError, "unknown format"):
            b.parse("\n".join(["00" * 8 + REC] * 4))
        with self.assertRaises(b.BootError):
            b.boot_slot("0e0000000e000101")

    def test_set_slot_writes_last_copy_first_and_stops_on_a_bad_readback(self):
        calls, now = [], {"rec": REC, "bad": False}

        def fake(slot, cmd, stdin=None, timeout=60, pw=""):
            calls.append(cmd)
            if "dd-nand" in cmd:
                new = b.plan(now["rec"], "b").hex() + now["rec"][10:]
                return R(("0" * 16 if now["bad"] else new).encode())
            if "cat /dev/${M}ro" in cmd:
                raw = bytearray(b"\xff" * 0x100000)
                for k in range(4):
                    raw[b.RECORD + 262144 * k:b.RECORD + 262144 * k + 16] = b.MAGIC + bytes.fromhex(now["rec"])
                return R(bytes(raw))
            return R(((b.MAGIC.hex() + now["rec"] + "\n") * 4 + "slot a\n").encode())
        original_ssh = b.ssh
        self.addCleanup(setattr, b, 'ssh', original_ssh)
        b.ssh = fake
        with tempfile.TemporaryDirectory() as d:
            old_backups = b.BACKUPS
            self.addCleanup(setattr, b, 'BACKUPS', old_backups)
            b.BACKUPS = Path(d)
            now["bad"] = True
            with self.assertRaisesRegex(b.BootError, "copy 3"):
                b.set_slot("b")
            self.assertEqual(sum("dd-nand" in c for c in calls), 1)  # stopped at the first bad copy
            self.assertEqual(len(list(Path(d).iterdir())), 1)  # the whole partition was saved first
            now["bad"] = False
            calls.clear()
            b.set_slot("b")
            self.assertEqual([c.split("seek=")[1].split()[0] for c in calls if "dd-nand" in c], [str(2056 + 262144 * k) for k in (3, 2, 1, 0)])
            calls.clear()
            b.set_slot("a")  # already boots A: nothing written
            self.assertFalse(any("dd-nand" in c for c in calls))

    def test_misc_change_between_status_and_backup_stops_before_writing(self):
        raw = bytearray(b"\xff" * 0x100000)
        for k in range(4):
            raw[b.RECORD + 262144 * k:b.RECORD + 262144 * k + 16] = b.MAGIC + bytes.fromhex(REC)
        raw[b.RECORD + 1] = 0  # changed magic after the first status read
        calls = []
        def fake(target, cmd, **kwargs):
            calls.append(cmd)
            return R(bytes(raw))
        with tempfile.TemporaryDirectory() as d, patch.object(b, 'state', return_value={'boot': 'a', 'record': REC, 'via': ('192.168.0.1', 22)}), \
             patch.object(b, 'ssh', side_effect=fake), patch.object(b, 'BACKUPS', Path(d)):
            with self.assertRaisesRegex(b.BootError, 'changed since'):
                b.set_slot('b')
        self.assertEqual(len(calls), 1)
        self.assertFalse(any('dd-nand' in cmd for cmd in calls))


if __name__ == "__main__":
    unittest.main()
