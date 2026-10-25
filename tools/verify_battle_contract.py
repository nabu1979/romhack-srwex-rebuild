#!/usr/bin/env python3
"""Read-only EX battle-control contract verifier. No patch or game-byte output.

These are independent EX discoveries, not a constant delta applied to SRW3.
Enemy prefix depth, result/display layout, and runtime behavior remain unverified.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

BOOT_SHA256 = '9cdc5cd2a63540d62a8f9c2edaa837eea6e06fb30580777a989f393f1e106f7b'
BASE = 0x80010000

def need(value, reason):
    if not value:
        raise ValueError(reason)

def verify(path):
    data = Path(path).read_bytes()
    need(hashlib.sha256(data).hexdigest() == BOOT_SHA256, 'Exact EX original BOOT required')
    need(data[:8] == b'PS-X EXE', 'PS-X EXE signature')
    need(struct.unpack_from('<I', data, 24)[0] == BASE, 'EX load base')
    def read(address, count):
        offset = address - BASE + 2048
        need(offset >= 2048 and offset + count <= len(data), 'Bounded BOOT read')
        return data[offset:offset + count]
    def word(address):
        return struct.unpack('<I', read(address, 4))[0]
    def eq(address, expected):
        need(word(address) == expected, 'Instruction/table mismatch at ' + hex(address))
    main_table = 0x80117780
    handlers = {6: 0x80062F40, 8: 0x80063018, 0x51: 0x800636CC,
                0x52: 0x80064708, 0x89: 0x8008C964, 0xD0: 0x800B34EC}
    for opcode, handler in handlers.items():
        eq(main_table + 4 * opcode, handler)
    # EX dispatcher table setup and original return-zero cooperative yield.
    eq(0x80062BB8, 0x3C028011)
    eq(0x80062BC0, 0x24517780)
    eq(0x80062BEC, 0x0040F809)
    eq(0x80062BF8, 0x10600093)
    # EX original GP initialization and VM operand/depth ownership.
    eq(0x8004D598, 0x3C1C8013)
    eq(0x8004D59C, 0x279C3C00)
    eq(0x80062980, 0xAF8002A8)  # reset gp+0x2a8 (depth)
    # Original relative call saves operand+4 in prefix[depth], increments depth,
    # and adds signed operand displacement to operand address (not next opcode).
    for address, expected in {
        0x80062F40: 0x3C028015, 0x80062F44: 0x24428C18,
        0x80062F48: 0x3C048013, 0x80062F4C: 0x8C843EA8,
        0x80062F50: 0x3C058013, 0x80062F54: 0x8CA53E88,
        0x80062F58: 0x00041880, 0x80062F5C: 0x24840001,
        0x80062F64: 0x24A20004, 0x80062F68: 0xAC620000,
        0x80062F70: 0xAC243EA8, 0x80062F9C: 0x00A22821,
    }.items():
        eq(address, expected)
    # 89 subdispatch points to EX-specific calculation and commit functions.
    eq(0x8008C970, 0x3C038012)
    eq(0x8008C97C, 0x2463A66C)
    eq(0x8011A67C, 0x8008D6DC)
    eq(0x8011A680, 0x8008EC18)
    need(read(0x80011E65, 8) == bytes.fromhex('89 04 d0 02 01 00 f0 00'),
         'Original calculation immediately precedes D0')
    need(read(0x80011DE0, 4) == bytes.fromhex('52 00 00 10'), 'Player prompt')
    need(read(0x80011D6B, 3) == bytes.fromhex('51 01 00'), 'Enemy prompt')
    need(read(0x80011F04, 2) == bytes.fromhex('89 05'), 'Original commit script')
    # Enemy caller confirmed from original relative-call semantics and context;
    # this does NOT prove full prefix or depth=6 in an actual EX battle.
    call_site = 0x8001743A
    need(read(call_site, 1) == b'\x06', 'Enemy caller opcode')
    displacement = struct.unpack('<i', read(call_site + 1, 4))[0]
    need(call_site + 1 + displacement == 0x80011BBB, 'Enemy call target')
    # Original short-call semantics independently prove both player return sites
    # and the nested commit return; no fixed depth is inferred from these sites.
    eq(0x80117780 + 5 * 4, 0x80062EE0)
    for address, expected in {
        0x80062EE4: 0x24428C18, 0x80062EEC: 0x8CA53EA8,
        0x80062EF4: 0x8C843E88, 0x80062F04: 0x24820002,
        0x80062F08: 0xAC620000, 0x80062F10: 0xAC253EA8,
        0x80062F2C: 0x00822021,
        # Player selects mapped bank for suboperand=0; displaced replay is exact.
        0x800647AC: 0x3C028015, 0x800647B0: 0x9444D704,
        0x800647B4: 0x3C028013, 0x800647B8: 0x8C423E88,
        0x80064818: 0x30820020, 0x80064824: 0x30820040,
        # Enemy reads mapped repeat bank, then merges the original injection bank.
        0x80063888: 0x3C028015, 0x8006388C: 0x9453D702,
        0x8006389C: 0x94423F7C, 0x800638A8: 0x02628025,
        0x800638AC: 0x32020020, 0x800638BC: 0x24025002,
        # Menu creation reads script menu type and writes the EX menu-type global.
        0x800649C8: 0x90A20001, 0x800649D4: 0xA022403C,
        # Choice lookup indexes original menu-selection storage.
        0x80063F98: 0x9063403C, 0x80063F9C: 0x2442E078,
    }.items():
        eq(address, expected)
    for return_address, target in [(0x8001138B, 0x80011BBB),
                                    (0x800112A3, 0x80011BBB),
                                    (0x80011EA0, 0x80011EFF)]:
        site = return_address - 3
        need(read(site, 1) == b'\x05', 'Original short call')
        displacement = struct.unpack('<h', read(site + 1, 2))[0]
        need(site + 1 + displacement == target, 'Original short-call target')
    # Original initialized ownership declarations, not arbitrary low-RAM pointers.
    original_tables = {
        0x80133C34: 0x8019C000,
        0x80133C38: 0x8019A218,
        0x80133C44: 0x8019AC28,
        0x80133C48: 0x8019A6B8,
        0x80133C4C: 0x8019B9C0,
    }
    for address, expected in original_tables.items():
        eq(address, expected)
    need(0x8019A218 + 74 * 16 == 0x8019A6B8, 'Original unit region extent')
    need(0x8019AC28 + 74 * 30 <= 0x8019B9C0, 'Conservative raw subset extent')
    contexts = {
        'player_prompt': (0x80011DDC, 32),
        'enemy_prompt': (0x80011D67, 32),
        'enemy_caller_before': (0x8001741F, 27),
        'enemy_caller_after': (0x8001743F, 32),
        'calculation_d0': (0x80011E65, 8),
        'commit_context': (0x80011F01, 32),
        'relative_call_handler': (0x80062F40, 112),
    }
    return {
        'schema': 'ex-original-battle-contract-v1',
        'boot_sha256': BOOT_SHA256,
        'handlers': {hex(k): hex(v) for k, v in handlers.items()},
        'vm': {'operand': '0x80133e88', 'depth': '0x80133ea8',
               'return_prefix': '0x80148c18', 'gp': '0x80133c00'},
        'original_table_initializers': {hex(k): hex(v) for k, v in original_tables.items()},
        'calculation': '0x8008d6dc', 'commit': '0x8008ec18',
        'enemy_call_site': hex(call_site), 'enemy_return': '0x8001743f',
        'enemy_call_target': '0x80011bbb',
        'context_sha256': {name: hashlib.sha256(read(a, n)).hexdigest()
                           for name, (a, n) in contexts.items()},
        'return_zero_cooperative_yield_verified': True,
        'enemy_full_prefix_and_depth_verified': False,
        'result_display_layout_verified': False,
        'media_modified': False, 'runtime_verified': False,
    }

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('boot', type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.boot), indent=2))
