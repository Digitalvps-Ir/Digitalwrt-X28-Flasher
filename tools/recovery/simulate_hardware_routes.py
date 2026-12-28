#!/usr/bin/env python3
"""Offline X28 transport and misc-write fault simulation; never opens USB or SSH.

This exercises the real guarded session engine with a synthetic one-MiB misc
partition and a fake Download Agent. It models host-visible outcomes, not
MediaTek silicon, NAND timing, electrical test points, or a booted router.
"""
import argparse
import contextlib
import io
import json
from pathlib import Path
import tempfile

import classify_uncertain_write as classify
import misc_entry
import slot_session as session

PRELOADER = (0x0E8D, 0x2000)
BROM = (0x0E8D, 0x0003)
MISC_ADDR = 0x700000
GUARD_ADDR = 0x900000
GUARD = b'unchanged-neighbour-guard'


def transport_state(usb_id, handshake=False):
    """Classify a simulated USB observation; a button action alone proves nothing."""
    if usb_id == BROM:
        return 'BROM_HANDSHAKE_SIMULATED' if handshake else 'BROM_USB_ONLY'
    if usb_id == PRELOADER:
        return 'PRELOADER_HANDSHAKE_SIMULATED' if handshake else 'PRELOADER_USB_ONLY'
    return 'NO_KNOWN_MTK_PORT'


class FakeDA:
    """One host-visible write result, including ACK/byte-state disagreement."""

    def __init__(self, original, outcome):
        self.memory = {MISC_ADDR: original, GUARD_ADDR: GUARD}
        self.outcome = outcome
        self.writes = 0

    def readflash(self, addr, length, filename, **_):
        data = self.memory[addr]
        if len(data) != length:
            return False
        Path(filename).write_bytes(data)
        return True

    def writeflash(self, addr, length, filename, **_):
        self.writes += 1
        data = Path(filename).read_bytes()
        assert addr == MISC_ADDR and length == 0x100000 and len(data) == length
        if self.outcome == 'no-ack-original':
            return False
        if self.outcome == 'no-ack-partial':
            # One record changed while the other three still select B.
            current = bytearray(self.memory[addr])
            off = session.MISC_COPIES[0]
            current[off:off + 16] = data[off:off + 16]
            self.memory[addr] = bytes(current)
            return False
        if self.outcome == 'ack-corrupt':
            current = bytearray(data)
            current[session.MISC_COPIES[2]] = 0xFF
            self.memory[addr] = bytes(current)
            return True
        self.memory[addr] = data
        return self.outcome == 'ack-complete'


def simulate_misc(outcome):
    if outcome not in ('ack-complete', 'no-ack-complete', 'no-ack-original', 'no-ack-partial', 'ack-corrupt'):
        raise ValueError('unknown simulated outcome')
    original = bytearray(b'\xff' * 0x100000)
    for off in session.MISC_COPIES:
        original[off:off + 16] = session.MISC_BEFORE
    original = bytes(original)
    candidate = misc_entry.misc_candidate(original)
    guard = ('neighbour', GUARD_ADDR, len(GUARD), session.digest(GUARD))
    spec = session.Spec('misc', MISC_ADDR, len(original), session.digest(original),
                        (guard,), misc_entry.validate_misc, session.digest(candidate), (guard,))
    da = FakeDA(original, outcome)
    with tempfile.TemporaryDirectory(prefix='x28-hardware-sim-') as tmp:
        stopped = False
        with contextlib.redirect_stdout(io.StringIO()):
            try:
                session.run_session(da, spec, original, candidate, tmp, mode='write')
            except ValueError:
                stopped = True
        journals = list(Path(tmp).glob('*/journal.jsonl'))
        if len(journals) != 1:
            raise RuntimeError('simulation did not produce exactly one journal')
        events = [json.loads(line) for line in journals[0].read_text().splitlines()]
        observed = da.memory[MISC_ADDR]
        classification = classify.classify('misc', original, candidate, observed)
    return {'outcome': outcome, 'session': 'STOP_UNVERIFIED' if stopped else 'TARGET_AND_GUARDS_VERIFIED',
            'write_calls': da.writes, 'journal_status': events[-1]['status'],
            'readback': classification['state'], 'misc_records': classification['misc_records'],
            'simulated_only': True}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--scenario', choices=('all', 'transport', 'misc'), default='all')
    args = parser.parse_args(argv)
    result = {'simulation': True, 'hardware_verified': False}
    if args.scenario in ('all', 'transport'):
        result['transport'] = {
            'reset_plus_usb_preloader_id': transport_state(PRELOADER),
            'brom_id_without_handshake': transport_state(BROM),
            'brom_id_with_handshake': transport_state(BROM, True),
            'missing_port': transport_state(None),
        }
    if args.scenario in ('all', 'misc'):
        result['misc'] = [simulate_misc(outcome) for outcome in
                          ('ack-complete', 'no-ack-complete', 'no-ack-original', 'no-ack-partial', 'ack-corrupt')]
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
