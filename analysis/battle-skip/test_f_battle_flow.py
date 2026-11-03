#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Synthetic anchor negatives; optional SHA-authenticated original positive.

Usage: python -B analysis/battle-skip/test_f_battle_flow.py [original_BOOT]
No private path or original game payload is distributed with these tests.
"""
import argparse
import importlib.util
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('ex_flow_verifier', ROOT / 'tools/verify_f_battle_flow.py')
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)

def offset(address):
    return address - v.LOAD_BASE + v.HEADER_BYTES

def rejected(callback, reason):
    try:
        callback()
    except ValueError:
        return
    raise AssertionError('Unexpected acceptance: ' + reason)

def run(original=None):
    # The sparse fixture contains authored expected short anchors only. It is
    # deliberately not an executable or an authenticated game input.
    highest = max(v.WORDS) + 4
    sparse = bytearray(offset(highest))
    for address, word in v.WORDS.items():
        struct.pack_into('<I', sparse, offset(address), word)
    for address, data in v.SCRIPTS.items():
        sparse[offset(address):offset(address) + len(data)] = data
    for address, (op, target) in v.CALLS.items():
        size = 2 if op == 5 else 4
        sparse[offset(address)] = op
        sparse[offset(address + 1):offset(address + 1) + size] = (target - address - 1).to_bytes(size, 'little', signed=True)
    fixture = bytes(sparse)
    v._verify_layout(fixture)
    rejected(lambda: v.verify_blob(fixture), 'synthetic fixture is not authenticated BOOT')
    rejected(lambda: v.verify_blob(b''), 'empty original')
    rejected(lambda: v.verify_blob(bytearray(fixture)), 'mutable input')
    rejected(lambda: v._verify_layout(fixture[:-1]), 'truncated structural fixture')
    mutations = 0
    for address, size in [(a, 4) for a in v.WORDS] + [(a, len(s)) for a, s in v.SCRIPTS.items()]:
        for byte in range(size):
            changed = bytearray(fixture)
            changed[offset(address) + byte] ^= 1
            rejected(lambda: v._verify_layout(bytes(changed)), f'anchor {address:08X}+{byte}')
            mutations += 1
    for address, (op, _) in v.CALLS.items():
        for byte in range(1 + (2 if op == 5 else 4)):
            changed = bytearray(fixture)
            changed[offset(address) + byte] ^= 1
            rejected(lambda: v._verify_layout(bytes(changed)), f'call {address:08X}+{byte}')
            mutations += 1
    authenticated = False
    if original is not None:
        blob = Path(original).read_bytes()
        report = v.verify_blob(blob)
        assert report['native_preparation_before_confirmation']
        assert report['zero_damage_does_not_imply_miss']
        for address in (0x80011CF3, 0x80011D6B, 0x80011E72, 0x80011ED9, 0x8008E8A0, 0x80091020):
            changed = bytearray(blob)
            changed[offset(address)] ^= 1
            rejected(lambda: v.verify_blob(bytes(changed)), f'authenticated input mutation {address:08X}')
        rejected(lambda: v.verify_blob(blob[:-4]), 'truncated original')
        authenticated = True
    return {'schema': 'ex-native-f-style-flow-tests-v1', 'synthetic_layout_passed': True,
            'single_byte_anchor_mutations_rejected': mutations,
            'synthetic_input_authentication_rejected': True,
            'original_positive_verified': authenticated,
            'original_authentication_negatives': 7 if authenticated else 0,
            'runtime_verified': False, 'media_modified': False}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('boot', nargs='?', type=Path)
    print(json.dumps(run(parser.parse_args().boot), indent=2))
