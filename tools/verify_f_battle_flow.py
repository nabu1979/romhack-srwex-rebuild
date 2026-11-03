#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Read-only EX preparation/normal-only boundary proof. Emits no game payload.

The public verifier requires exact original BOOT identity. Internal layout checks
are separated only so synthetic tests can exercise individual rejected anchors.
This proves authored static boundaries, not runtime or all-skill equivalence.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

BOOT_SHA256 = '9cdc5cd2a63540d62a8f9c2edaa837eea6e06fb30580777a989f393f1e106f7b'
LOAD_BASE = 0x80010000
HEADER_BYTES = 2048
# Short independent instruction/table anchors, not function or asset copies.
WORDS = {
    0x80117900: 0x800D544C,  # main opcode60
    0x8011B358: 0x800D5600,  # audio readiness sub5
    0x8011B35C: 0x800D5620,  # battle BGM selection sub6
    0x800D5604: 0x9043E509,  # native ready flag
    0x800D5614: 0x24026001,
    0x800D5918: 0x0C0139AD, # native audio queue, not replacement BGM
    0x8011A678: 0x8008D0F8, # opponent command preparation89/03
    0x8011A67C: 0x8008D6DC, # original calculation89/04
    0x8011A680: 0x8008EC18, # original commit89/05
    0x8011A6A4: 0x80090ED8, # original resource/state89/0E
    0x800B35C0: 0x10400005, # existing D0 gate's original branch
    0x800B35C4: 0,
    0x8011A5F0: 0x80085AAC, #91/02 render flag command
    0x80085AD0: 0x2404FFDF,
    0x80117940: 0x800CDDD0, #70 animation subdispatcher
    0x8011B090: 0x800CDE14, #70/00 image source loader
    0x8011B098: 0x800CE404, #70/02 whole file load
    0x8011B0A0: 0x800CEB58, #70/04 image loader
    0x800CDE50: 0x0C01480C,
    0x800CDE9C: 0x0C01480C,
    0x800CE418: 0x0C014902,
    0x800CEBD4: 0x0C01480C,
    0x800D0A98: 0x0C01480C,
    0x8008E684: 0x34420002, # establish hit bit before damage mitigation
    0x8008E82C: 0x0C024418, # native barrier-like threshold/category helper
    0x8008E898: 0x96620000,
    0x8008E89C: 0x00009021, # zero damage accumulator
    0x8008E8A0: 0x3042FFBF, # clears special40, preserves hit2
    0x8008E8A4: 0xA6620000,
    0x8008E8E4: 0xA124001B, # record defense category/cost
    0x8008E8EC: 0xA124001A,
    0x80091010: 0x9044001A, # original resource handler reads defense cost
    0x8009101C: 0x00441023,
    0x80091020: 0xA4620018, # original EN write, never replaced
}
SCRIPTS = {
    0x80011CF3: bytes.fromhex('60 06 60 05'),
    0x80011D2A: bytes.fromhex('89 03'),
    0x80011D6B: bytes.fromhex('51 01 00'),
    0x80011DE0: bytes.fromhex('52 00 00 10'),
    0x80011E65: bytes.fromhex('89 04'),
    0x80011E67: bytes.fromhex('D0 02 01 00'),
    0x80011E6B: bytes.fromhex('F0 00 0D 00'),
    0x80011E6F: bytes.fromhex('91 02 00'),
    0x80011E7A: bytes.fromhex('89 0A'),
    0x80011ED9: bytes.fromhex('89 0E 00'),
    0x80011EF0: bytes.fromhex('89 0E 01'),
    0x80011F04: bytes.fromhex('89 05'),
    0x80018594: bytes.fromhex('50 01 00 50 01 10 60 05'),
    0x8001859F: bytes.fromhex('70 04 70 19'),
}
CALLS = {
    0x80011CF7: (6, 0x80010B50),
    0x80011D0E: (6, 0x80010B50),
    0x80011E4A: (6, 0x80017098),
    0x80011E72: (6, 0x80018594),
    0x80011E77: (5, 0x80013874),
    0x80011E7F: (6, 0x800170B4),
    0x80011E9D: (5, 0x80011EFF),
}

def need(ok, message):
    if not ok:
        raise ValueError(message)

def _verify_layout(blob):
    """Internal structural checks; this function alone grants no authorization."""
    def read(address, size):
        offset = address - LOAD_BASE + HEADER_BYTES
        need(offset >= HEADER_BYTES and offset + size <= len(blob), 'Bounded EX read')
        return blob[offset:offset + size]
    for address, expected in WORDS.items():
        need(read(address, 4) == struct.pack('<I', expected), f'EX word anchor {address:08X}')
    for address, expected in SCRIPTS.items():
        need(read(address, len(expected)) == expected, f'EX script anchor {address:08X}')
    for address, (opcode, target) in CALLS.items():
        need(read(address, 1)[0] == opcode, f'EX call opcode {address:08X}')
        size = 2 if opcode == 5 else 4
        displacement = int.from_bytes(read(address + 1, size), 'little', signed=True)
        need(address + 1 + displacement == target, f'EX relative call {address:08X}')
    # Original F0 displacement is relative to operand, not next instruction.
    operand = 0x80011E6C
    distance = int.from_bytes(read(operand + 1, 2), 'little', signed=True)
    need(operand + 1 + distance == 0x80011E7A, 'Original shortpath rejoin')

def verify_blob(blob):
    need(isinstance(blob, bytes), 'Immutable original EX BOOT bytes required')
    need(hashlib.sha256(blob).hexdigest() == BOOT_SHA256, 'Exact original EX BOOT SHA-256 required')
    need(blob[:8] == b'PS-X EXE', 'EX executable signature')
    base, size = struct.unpack_from('<II', blob, 24)
    need(base == LOAD_BASE and size > 0 and HEADER_BYTES + size <= len(blob), 'EX loaded extent')
    _verify_layout(blob)
    return {
        'schema': 'ex-native-f-style-flow-v1', 'boot_sha256': BOOT_SHA256,
        'word_anchors': len(WORDS), 'script_anchors': len(SCRIPTS), 'relative_calls': len(CALLS),
        'preparation': {'bgm': '0x80011cf3', 'wait': '0x80011cf5', 'opponent_commands': '0x80011d2a'},
        'confirmation': {'enemy': '0x80011d6b', 'player': '0x80011de0'},
        'calculation': '0x80011e65', 'decision': '0x80011e67',
        'normal_only': {'start': '0x80011e6f', 'animation_call': '0x80011e72', 'map_restore_call': '0x80011e77'},
        'shared_postlude': {'rejoin': '0x80011e7a', 'resource_commands': ['0x80011ed9', '0x80011ef0'], 'commit': '0x80011f04'},
        'barrier_hit_zero': {'hit_bit_set': '0x8008e684', 'zero_damage': '0x8008e89c', 'preserve_hit_bit': '0x8008e8a0', 'native_defense_cost': '0x80091020'},
        'native_preparation_before_confirmation': True,
        'native_animation_loaders_after_decision': True,
        'flow_relocation_required': False,
        'zero_damage_does_not_imply_miss': True,
        'named_special_skill_mapping_verified': False,
        'runtime_verified': False, 'media_modified': False,
    }

def verify(path):
    return verify_blob(Path(path).read_bytes())

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('boot', type=Path)
    print(json.dumps(verify(parser.parse_args().boot), indent=2))
