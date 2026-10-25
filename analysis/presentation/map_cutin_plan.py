# SPDX-License-Identifier: MIT
"""EX named MAP cut-in removal, corrected native dispatch; pure-copy only.

V1 used an incorrect effect-table base (0x36). Native operand arithmetic proves
0x32. Both requested families share this presentation block. Keep setup and
full cleanup, and do not modify neighboring effect4F. Runtime remains untested.
"""
import hashlib
import struct
BOOT_SHA='9cdc5cd2a63540d62a8f9c2edaa837eea6e06fb30580777a989f393f1e106f7b'
EFF_SHA='b83aeb37ff42f80e39d09985eab75e4ed26b2032c2ea071a5cd8124448dfa982'
ORIGINAL_SIZE=53826
CAPACITY=55296
PRESENTATION,CLEANUP=0xcb17,0xcb3c

def need(ok,message):
    if not ok: raise ValueError(message)
def sha(data):return hashlib.sha256(data).hexdigest()
def relative_branch(site,target):
    delta=target-(site+1)
    need(-32768<=delta<=32767,'Signed branch range')
    return bytes((3,))+struct.pack('<h',delta)
def effect_route(eff,effect,repeat=False):
    operand=0x31
    entry=operand+1+4*effect+2*bool(repeat)
    target=entry+struct.unpack_from('<h',eff,entry)[0]
    need(eff[target]==6,'Expected original effect call')
    return target+1+struct.unpack_from('<i',eff,target+1)[0]
def transformed_copy(boot,eff):
    need(sha(boot)==BOOT_SHA,'Wrong original EX executable')
    need(len(eff)==ORIGINAL_SIZE,'Unexpected MAP length; never repair v1 in place')
    canonical=bytearray(eff)
    need(canonical[0x19e0] in (2,180),'Unexpected title hold')
    canonical[0x19e0]=2
    need(sha(canonical)==EFF_SHA,'Unexpected MAP effect changes')
    gates={0x8011778c:0x80062e60,0x80010488:0x80062cfc,
           0x8009db34:0x34425001,0x8009db84:0x34425001}
    for pc,w in gates.items():
        need(struct.unpack_from('<I',boot,pc-0x8000f800)[0]==w,'Native dispatch proof')
    for effect,main,call,prelude in ((0x4d,0x46b5,0x46bb,0xcaaf),(0x4e,0x4a85,0x4a8b,0xcdc3)):
        need(all(effect_route(eff,effect,r)==main for r in (False,True)),'First/repeat effect route')
        need(eff[call]==6 and call+1+struct.unpack_from('<i',eff,call+1)[0]==prelude,'Prelude call')
    for weapon,selector,effect in ((349,1,0x4d),(354,1,0x4d),(368,2,0x4e)):
        entry=0x8002400c+4*weapon
        raw=entry+struct.unpack_from('<I',boot,entry-0x8000f800)[0]
        need(boot[raw-0x8000f800]&63==selector,'Original weapon selector')
        slot=0x80011f6c+2+2*selector
        branch=slot+struct.unpack_from('<h',boot,slot-0x8000f800)[0]
        need(boot[branch-0x8000f800:branch-0x8000f800+5]==bytes((0x81,3,1,effect,0)), 'Weapon effect command')
    for destination,expected in ((0xcaaf,[0x46bb]),(0xcdc3,[0x4a8b])):
        calls=[p for p in range(len(eff)-4) if eff[p]==6 and
               p+1+struct.unpack_from('<i',eff,p+1)[0]==destination]
        need(calls==expected,'Known prelude callers')
    need(effect_route(eff,0x4f)==0x4be8,'Neighbor effect scope boundary')
    need(eff[PRESENTATION:PRESENTATION+3]==bytes((0x61,0,0x85)),'Presentation preimage')
    need(eff[CLEANUP:CLEANUP+2]==bytes((0x61,3)),'Full cleanup entry')
    out=bytearray(eff)
    out[PRESENTATION:PRESENTATION+3]=relative_branch(PRESENTATION,CLEANUP)
    allowed=set(range(PRESENTATION,PRESENTATION+3))
    need(len(out)==len(eff) and all(a==b or i in allowed for i,(a,b) in enumerate(zip(eff,out))),'Exact patch scope')
    report={'schema':'ex-map-cutin-plan-v2','input_sha256':sha(eff),'output_sha256':sha(out),
            'weapon_ids':[349,354,368],'effect_ids':[0x4d,0x4e],
            'native_effect_table_base':0x32,'patch_sites':[PRESENTATION],
            'clone_size':0,'output_size':len(out),'capacity':CAPACITY,
            'v1_scope_error_corrected':True,'neighbor_effect4f_unchanged':True,
            'preserved':['original resource/palette setup','full original cleanup','callstack/return','MAP gameplay'],
            'omitted':'character presentation, associated voice/dialogue and its completion wait',
            'runtime_verified':False,'media_modified':False}
    return bytes(out),report
