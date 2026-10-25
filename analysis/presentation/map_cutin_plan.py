# SPDX-License-Identifier: MIT
"""Bounded EX MAP cut-in presentation removal; pure copy, no media writes.

Keep original resource/palette setup and full cleanup. Cyflash's shared path
is cloned so other weapons remain unchanged. Runtime verification pending.
"""
import hashlib
import struct

BOOT_SHA = '9cdc5cd2a63540d62a8f9c2edaa837eea6e06fb30580777a989f393f1e106f7b'
EFF_SHA = 'b83aeb37ff42f80e39d09985eab75e4ed26b2032c2ea071a5cd8124448dfa982'
ORIGINAL_SIZE = 53826
CAPACITY = 55296
SETUP = (0xcb0a, 0xcb17)
CLEANUP = (0xcb3c, 0xcb50)
CY_BRANCH = 0xcdf4
PSY_START, PSY_CLEANUP = 0xce44, 0xce69

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def relative_branch(site, target):
    delta = target - (site + 1)
    need(-32768 <= delta <= 32767, 'Signed branch range')
    return bytes((3,)) + struct.pack('<h', delta)

def transformed_copy(boot, eff):
    need(sha(boot) == BOOT_SHA, 'Wrong original EX executable')
    need(len(eff) == ORIGINAL_SIZE, 'Unexpected MAP length')
    # Only the independently reviewed title hold change may precede this.
    canonical = bytearray(eff)
    need(canonical[0x19e0] in (2, 180), 'Unexpected title hold')
    canonical[0x19e0] = 2
    need(sha(canonical) == EFF_SHA, 'Unexpected MAP effect changes')
    for pc, expected in {0x8011778c:0x80062e60,
                         0x8011b53c:0x800d7334,
                         0x8011b464:0x800d6560}.items():
        need(struct.unpack_from('<I', boot, pc - 0x8000f800)[0] == expected,
             'Original VM gate ' + hex(pc))
    need(eff[CY_BRANCH] == 3 and CY_BRANCH + 1 +
         struct.unpack_from('<h', eff, CY_BRANCH + 1)[0] == SETUP[0], 'Cyflash join')
    need(eff[PSY_START:PSY_START+2] == bytes((0x61,0)), 'Psycho presentation start')
    need(eff[PSY_CLEANUP:PSY_CLEANUP+2] == bytes((0x61,3)), 'Psycho cleanup')
    # Fixed dispatch grammar: copied setup is 7B/02, 0A(delay), 7C/00.
    # Copied cleanup is 61/03,61/04,81/1C,7B/01,7C/00,7B/00,08(return).
    # None has a script-relative operand; palette arguments are native data.
    prefix = eff[slice(*SETUP)]
    tail = eff[slice(*CLEANUP)]
    need(len(prefix) == 13 and len(tail) == 20 and tail[-1] == 8, 'Clone grammar bounds')
    out = bytearray(eff)
    clone_at = len(out)
    out.extend(prefix + tail)
    out[CY_BRANCH:CY_BRANCH+3] = relative_branch(CY_BRANCH, clone_at)
    out[PSY_START:PSY_START+3] = relative_branch(PSY_START, PSY_CLEANUP)
    need(len(out) <= CAPACITY, 'Existing final-sector allocation exceeded')
    allowed = set(range(CY_BRANCH,CY_BRANCH+3)) | set(range(PSY_START,PSY_START+3))
    need(all(a == b or i in allowed for i,(a,b) in enumerate(zip(eff,out))), 'Changed unrelated bytes')
    need(out[SETUP[0]:CLEANUP[1]] == eff[SETUP[0]:CLEANUP[1]], 'Shared effect4C changed')
    report = {'schema':'ex-map-cutin-plan-v1','input_sha256':sha(eff),'output_sha256':sha(out),
              'weapon_ids':[349,354,368], 'clone_at':clone_at,'clone_size':33,
              'output_size':len(out),'capacity':CAPACITY,
              'patch_sites':[CY_BRANCH,PSY_START],
              'preserved':['original MAP gameplay/main effects','original setup and full cleanup',
                           'shared effect4C','original call stack and return'],
              'omitted':'character presentation, associated voice/dialogue and its completion wait',
              'runtime_verified':False,'media_modified':False}
    return bytes(out), report
