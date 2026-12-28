"""Offline uncertainty classification; no USB or modem access."""
import unittest
import json
import io
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

from tests import TOOLS  # noqa: F401
import classify_uncertain_write as c


def misc(a=15, b=14):
    data = bytearray(b'\xff' * c.SIZES['misc'])
    record = c.MAGIC + bytes((a, 1, 0, 0, b, 0, 1, 0))
    for off in c.COPIES:
        data[off:off + 16] = record
    return bytes(data)


class UncertainWriteTests(unittest.TestCase):
    def test_candidate_bytes_are_evidence_but_never_an_acknowledged_write(self):
        original, candidate = misc(14, 15), misc(15, 14)
        result = c.classify('misc', original, candidate, candidate)
        self.assertEqual((result['state'], result['misc_records']), ('CANDIDATE_BYTES_OBSERVED', 'agree'))
        self.assertFalse(result['write_verified'])
        self.assertIn('not acknowledged', result['next'])

    def test_original_and_partial_read_do_not_authorize_retry(self):
        original, candidate = misc(14, 15), misc(15, 14)
        self.assertEqual(c.classify('misc', original, candidate, original)['state'], 'ORIGINAL_BYTES_OBSERVED')
        self.assertEqual(c.classify('misc', original, candidate, candidate[:-1])['state'], 'INCOMPLETE_READBACK')

    def test_mixed_or_invalid_misc_overrides_byte_match(self):
        original, candidate = misc(14, 15), misc(15, 14)
        mixed = bytearray(candidate)
        mixed[c.COPIES[-1] + 8] = 14
        self.assertEqual(c.classify('misc', original, candidate, bytes(mixed))['state'], 'MISC_RECORD_UNSAFE')
        invalid = bytearray(candidate)
        invalid[c.COPIES[0]] = 0xff
        self.assertEqual(c.classify('misc', original, candidate, bytes(invalid))['state'], 'MISC_RECORD_UNSAFE')

    def test_changed_data_sources_must_differ(self):
        original = misc()
        with self.assertRaisesRegex(ValueError, 'identical'):
            c.classify('misc', original, original, original)

    def test_cli_classifies_local_captures_without_hardware(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name, data in (('original', misc(14, 15)), ('candidate', misc(15, 14)), ('readback', misc(15, 14))):
                (root / name).write_bytes(data)
            out = io.StringIO()
            with redirect_stdout(out):
                code = c.main(['--target', 'misc', '--original', str(root / 'original'),
                               '--candidate', str(root / 'candidate'), '--readback', str(root / 'readback')])
            self.assertEqual(code, 0)
            self.assertFalse(json.loads(out.getvalue())['write_verified'])


if __name__ == '__main__':
    unittest.main()
