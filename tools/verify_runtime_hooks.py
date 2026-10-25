#!/usr/bin/env python3
"""Read-only, SHA-gated authentication of independently reviewed EX hook sites.

Emits aggregate addresses and known preimages only. Does not patch media or emit
original game code. The full original BOOT, not a previous patched build, is the
input contract. Runtime availability is not established by this verifier.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import struct
from pathlib import Path

BOOT_SHA256 = '9cdc5cd2a63540d62a8f9c2edaa837eea6e06fb30580777a989f393f1e106f7b'
LOAD_BASE = 0x80010000
HEADER_BYTES = 2048
# Each row is independently reviewed, not discovered from the supplied input.
HOOKS = (
    ('map_file_loader_first', 0x8005228C, 0x27BDFFD8),
    ('map_file_loader_delay', 0x80052290, 0x00A05821),
    ('calculation_table', 0x8011A67C, 0x8008D6DC),
    ('commit_table', 0x8011A680, 0x8008EC18),
    ('player_input_first', 0x800647B4, 0x3C028013),
    ('player_input_delay', 0x800647B8, 0x8C423E88),
    ('enemy_input_first', 0x800638A8, 0x02628025),
    ('enemy_input_delay', 0x800638AC, 0x32020020),
    ('d0_branch', 0x800B35C0, 0x10400005),
    ('d0_delay', 0x800B35C4, 0x00000000),
    ('root_first', 0x80062950, 0x3C028001),
    ('root_delay', 0x80062954, 0x8C4205F8),
    ('window_first', 0x8006A92C, 0x00009821),
    ('window_delay', 0x8006A930, 0x001E1080),
    ('capture_81_1d_table', 0x8011A86C, 0x8009F068),
    ('sdk_store_image_callback', 0x80122734, 0x801002A4),
)

def need(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)

def verify_blob(blob: bytes) -> dict:
    need(isinstance(blob, bytes), 'Expected immutable BOOT bytes')
    need(hashlib.sha256(blob).hexdigest() == BOOT_SHA256,
         'Original EX BOOT SHA-256 mismatch; no hook authorization')
    need(len(blob) >= HEADER_BYTES, 'Truncated PS-X EXE header')
    need(blob[:8] == b'PS-X EXE', 'Original PS-X EXE signature mismatch')
    load, size = struct.unpack_from('<II', blob, 0x18)
    need(load == LOAD_BASE, 'Unexpected EX load base')
    need(size > 0 and HEADER_BYTES + size <= len(blob), 'Invalid EX text extent')
    rows = []
    for role, address, expected in HOOKS:
        need(address % 4 == 0, 'Unaligned authored hook binding')
        offset = address - load
        need(0 <= offset and offset + 4 <= size, 'Hook outside original loaded text')
        actual = struct.unpack_from('<I', blob, HEADER_BYTES + offset)[0]
        need(actual == expected, f'Original preimage mismatch for {role}')
        rows.append({'role': role, 'address': f'0x{address:08x}',
                     'original_word': f'0x{expected:08x}'})
    return {'schema': 'ex-runtime-hook-preimages-v1', 'boot_sha256': BOOT_SHA256,
            'hooks': rows, 'authenticated_hook_word_count': len(rows),
            'media_modified': False, 'runtime_verified': False}

def verify(path: Path | str) -> dict:
    return verify_blob(Path(path).read_bytes())

def self_test(blob: bytes) -> dict:
    verify_blob(blob)
    variants = [('empty', b''), ('truncated', blob[:-4])]
    for role in ('player_input_first', 'capture_81_1d_table', 'sdk_store_image_callback', 'map_file_loader_first', 'map_file_loader_delay'):
        address = next(a for r, a, _ in HOOKS if r == role)
        offset = HEADER_BYTES + address - LOAD_BASE
        changed = bytearray(blob)
        changed[offset] ^= 1
        variants.append((f'modified_{role}', bytes(changed)))
    rejected = []
    for name, variant in variants:
        try:
            verify_blob(variant)
        except ValueError:
            rejected.append(name)
        else:
            raise ValueError(f'Negative authentication test accepted {name}')
    return {'original_passed': True, 'wrong_inputs_rejected': rejected,
            'test_inputs_in_memory_only': True}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('boot', type=Path)
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    original = args.boot.read_bytes()
    result = verify_blob(original)
    if args.self_test:
        result['self_test'] = self_test(original)
    print(json.dumps(result, indent=2))
