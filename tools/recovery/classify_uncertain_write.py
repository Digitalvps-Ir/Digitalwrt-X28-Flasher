#!/usr/bin/env python3
"""Offline, read-only classification of a fresh read-back after an unacknowledged write.

This program opens three local captures and never connects to a modem. Matching
bytes are evidence about the captured partition, not a DA acknowledgement,
boot test, or authorization to retry or reboot.
"""
import argparse
import json
from pathlib import Path

SIZES = {'misc': 0x100000, 'rootfs_a': 0x4000000, 'rootfs_b': 0x4000000}
MAGIC = b'\x00AB0\xff\xff\xff\xff'
COPIES = tuple(0x800 + i * 0x40000 for i in range(4))


def misc_record_state(data):
    """Describe only the four copies; do not infer which copy the preloader used."""
    if len(data) != SIZES['misc']:
        return 'wrong-size'
    records = [data[off:off + 16] for off in COPIES]
    if any(not rec.startswith(MAGIC) for rec in records):
        return 'invalid-magic'
    return 'agree' if len(set(records)) == 1 else 'mixed'


def classify(target, original, candidate, observed):
    """Return a conservative result without issuing any I/O to hardware."""
    if target not in SIZES:
        raise ValueError('target must be misc, rootfs_a or rootfs_b')
    size = SIZES[target]
    if len(original) != size or len(candidate) != size or len(observed) != size:
        return {'state': 'INCOMPLETE_READBACK', 'target': target, 'write_verified': False,
                'next': 'Keep the captures and obtain a complete read-only partition read before any decision.'}
    if original == candidate:
        raise ValueError('original and candidate are identical; no changed-data write can be classified')
    record = misc_record_state(observed) if target == 'misc' else None
    if observed == candidate:
        state = 'CANDIDATE_BYTES_OBSERVED'
        next_step = ('All captured bytes match the candidate, but the write was not acknowledged. Preserve the run and review '
                     'independent guard reads and boot evidence; do not call this an accepted misc write or retry automatically.')
    elif observed == original:
        state = 'ORIGINAL_BYTES_OBSERVED'
        next_step = ('The read-back matches the original, not the candidate. The unacknowledged write did not establish the '
                     'requested change. Preserve the run; do not retry automatically.')
    else:
        state = 'OTHER_OR_PARTIAL_BYTES'
        next_step = ('The read-back matches neither source. Stop; preserve the full captures and inspect the NAND state '
                     'before any power cycle or write.')
    if target == 'misc' and record != 'agree':
        state = 'MISC_RECORD_UNSAFE'
        next_step = ('The four misc records are invalid or disagree. Do not assume a boot slot, reboot, retry, or use a '
                     'USB misc restore path without hardware evidence and a reviewed recovery procedure.')
    return {'state': state, 'target': target, 'misc_records': record, 'write_verified': False, 'next': next_step}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--target', required=True, choices=tuple(SIZES))
    parser.add_argument('--original', type=Path, required=True)
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--readback', type=Path, required=True)
    args = parser.parse_args(argv)
    # Refuse unexpectedly large files before reading them. The diagnostic is a bounded local comparison.
    for path in (args.original, args.candidate, args.readback):
        if not path.is_file() or path.stat().st_size > SIZES[args.target]:
            parser.error('each input must be a regular partition capture of at most the expected size')
    result = classify(args.target, args.original.read_bytes(), args.candidate.read_bytes(), args.readback.read_bytes())
    print(json.dumps(result, indent=2))
    return 0 if result['state'] in ('CANDIDATE_BYTES_OBSERVED', 'ORIGINAL_BYTES_OBSERVED') else 2


if __name__ == '__main__':
    raise SystemExit(main())
