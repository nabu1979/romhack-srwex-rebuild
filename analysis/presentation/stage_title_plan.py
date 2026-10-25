# SPDX-License-Identifier: MIT
"""EX-only stage-title candidate. Pure in-memory transforms, no media writer.

Independent addresses from original SLPS_025.29. Static evidence, NOT emulator
verification. Keep native sprite resources; do not transplant SRW3 English-hide
patches or normalize graphics. Presentation duration is updates, not wall time.
"""
import hashlib
import struct

BOOT_SHA = '9cdc5cd2a63540d62a8f9c2edaa837eea6e06fb30580777a989f393f1e106f7b'
EFF_SHA = 'b83aeb37ff42f80e39d09985eab75e4ed26b2032c2ea071a5cd8124448dfa982'
BACKGROUND = ((0x80010c6b, 0x96), (0x80010c7c, 0x97), (0x80010c8d, 0x98))
VOICE_CALL = 0x8009f1cc
MAP_FLAG = 0x80010c92
HOLD = 0x19e0
JOB_BEGIN, JOB_END = 0x184e, 0x19ea

def need(value, message):
    if not value:
        raise ValueError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def word(boot, pc):
    return struct.unpack_from('<I', boot, pc - 0x8000f800)[0]

def title_job(eff):
    """Walk only known EX root opcodes; all conditional targets stay aligned."""
    p, rows = JOB_BEGIN, []
    while p < JOB_END:
        op = eff[p]
        if op < 191: n = 1
        elif op in (0xf5, 0xf6): n = 2
        elif op == 0xf7: n = 4
        elif op == 0xf9: n = 3
        elif op == 0xf0: n = 12
        elif op == 0xfa and eff[p+1] in (0x29, 0x44): n = 6
        elif op == 0xfb and eff[p+1] in (0x11, 0x12):
            n = 4 if eff[p+1] == 0x11 else 3
        elif op == 0xe0: n = 7
        elif op in (0xec, 0xff): n = 1
        else: raise ValueError('Unexpected title opcode at ' + hex(p))
        rows.append((p, op, n)); p += n
    need(p == JOB_END and rows[-1][1] == 0xff, 'Root end')
    boundaries = {r[0] for r in rows}
    for p, op, n in rows:
        if op in (0xf7, 0xf9):
            q = p + (2 if op == 0xf7 else 1)
            target = q + int.from_bytes(eff[q:q+2], 'little', signed=True)
            need(target in boundaries, 'Branch target is not an instruction')
            need(target > p and target <= HOLD, 'Unexpected loop or hold bypass')
    need(HOLD in boundaries and eff[HOLD] == 2, 'Original two-update hold')
    # Native completion signal14, wait15, cleanup3 then0, termination.
    need(eff[HOLD+1:HOLD+10] == bytes((0xf5,0x94,0xf6,0x95,0xf5,0x83,0xf5,0x80,0xff)), 'Completion handshake')
    return rows

def plan(boot, eff):
    need(sha(boot) == BOOT_SHA, 'Wrong original EX executable')
    need(sha(eff) == EFF_SHA and len(eff) == 53826, 'Wrong original EX title job')
    # Main VM dispatch, job creation, signal/wait, titlevoice and map flag.
    gates = {
        0x8011778c:0x80062e60, 0x80117958:0x800d68cc,
        0x80117984:0x8009da68, 0x8011b494:0x800d6910,
        0x8011a840:0x8009ed50, 0x8011a874:0x8009f1a0,
        0x80117028:0x8005ab48, 0x8011702c:0x8005ab9c,
        0x8005929c:0x2c6200bf, 0x800592a4:0x2462ffff,
        0x800592a8:0xa2020019, 0x8005a8b0:0x2622000c,
        VOICE_CALL:0x0c0139ad, VOICE_CALL+4:0x00852025,
        VOICE_CALL+12:0x24026001,
    }
    for pc, expected in gates.items():
        need(word(boot, pc) == expected, 'EX dispatch gate ' + hex(pc))
    # Main76/00 creates a job at relative operand183D +17 =184E.
    need(eff[0x1834:0x1836] == bytes((0x76,0)), 'Title root')
    need(0x183d + int.from_bytes(eff[0x183d:0x183f], 'little', signed=True) == JOB_BEGIN, 'Title child target')
    need(eff[0x1840:0x184a] == bytes((0x69,0x14,0x81,0x1f,0x62,1,0x6a,0x15,0x69,0)), 'Voice/signal root')
    rows = title_job(eff)
    patches = []
    for pc, selector in BACKGROUND:
        off = pc - 0x8000f800; before = bytes((0x81,0x12,selector))
        need(boot[off:off+3] == before, 'Route background')
        # Main03 adds signed+2 to operand pointer: lands just after command.
        patches.append(('boot', off, before, bytes((3,2,0))))
    need(boot[MAP_FLAG-2-0x8000f800:MAP_FLAG+1-0x8000f800] == bytes((0x80,0x0a,0)), 'Map draw command')
    patches += [('boot', MAP_FLAG-0x8000f800, bytes((0,)), bytes((1,))),
                ('boot', VOICE_CALL-0x8000f800, struct.pack('<I', gates[VOICE_CALL]), bytes(4)),
                ('eff', HOLD, bytes((2,)), bytes((180,)))]
    return patches, {'root_instructions':len(rows), 'original_hold_updates':2,
                     'candidate_hold_updates':180, 'background_selectors':[x[1] for x in BACKGROUND],
                     'runtime_verified':False, 'english_subtitle_hidden':False,
                     'original_sprite_assets_preserved':True}

def transformed_copy(boot, eff):
    patches, facts = plan(boot, eff)
    out = {'boot':bytearray(boot), 'eff':bytearray(eff)}
    allowed = {'boot':set(), 'eff':set()}
    for name, off, before, after in patches:
        need(bytes(out[name][off:off+len(before)]) == before, 'Patch overlap/preimage')
        out[name][off:off+len(before)] = after
        allowed[name].update(off+i for i,(a,b) in enumerate(zip(before,after)) if a != b)
    for name, original in [('boot',boot),('eff',eff)]:
        actual = {i for i,(a,b) in enumerate(zip(original,out[name])) if a != b}
        need(len(original) == len(out[name]) and actual == allowed[name], 'Exact changed offsets')
    return bytes(out['boot']), bytes(out['eff']), facts
