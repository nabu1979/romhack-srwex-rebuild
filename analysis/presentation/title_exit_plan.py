# SPDX-License-Identifier: MIT
"""EX title exit only; original-authenticated pure delta, no media writer.
The entry fade and every title cleanup/synchronization operation are retained.
Native branch and caller gates must be proven from EX, not SRW2 addresses.
"""
import importlib.util
import struct
from pathlib import Path

def module(name,filename):
    spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(filename))
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value

title=module('ex_exit_original_title','stage_title_plan.py')
fade=module('ex_exit_original_fade','title_fade_candidate.py')

SITES=(('eff',0x184a,bytes((0x70,0x47,16))),
       ('boot',0x80010ca5-0x8000f800,bytes((0x70,0x46,16))))
NEXT=bytes((3,2,0))
GATES={0x8011778c:0x80062e60,0x80062e84:0x00822021,
 0x80062e8c:0xac243e88,0x80062e94:0x3402f000,
 0x80062e2c:0xaf8002b0,
 0x8011b1a8:0x800d3050,0x8011b1ac:0x800d3244,
 0x800d30b0:0x30820001,0x800d30bc:0x24026002,
 0x800d31ac:0x00641023,0x800d3330:0x00431021,
 0x800d333c:0x2c420100,0x800d33b0:0x0c016336}
CALLER_CONTEXT=(0x80010c9d-0x8000f800,
 bytes.fromhex('06 b2 fe ff ff 80 0a 01 70 46 10 80 02 3f 81 0d 00'))

def need(value,reason):
    if not value:raise ValueError(reason)

def plan(boot,eff):
    title.plan(boot,eff)
    fade.plan(boot,eff)
    for pc,word in GATES.items():
        need(struct.unpack_from('<I',boot,pc-0x8000f800)[0]==word,'Native exit gate '+hex(pc))
    off,expected=CALLER_CONTEXT
    need(boot[off:off+len(expected)]==expected,'Original post-title caller')
    need(eff[0x184d]==8,'Original title return')
    need(boot[0x14d7:0x14da]==bytes((0x70,0x46,16)),'Later original brighten retained')
    patches=[]
    for owner,off,pre in SITES:
        need((boot if owner=='boot' else eff)[off:off+3]==pre,'Exact exit fade preimage')
        patches.append((owner,off,pre,NEXT))
    return patches,{'schema':'ex-title-exit-no-blackout-v1',
      'removed':'only title-exit darken47 and immediate caller brighten46',
      'retained':['entry fade46','title root and child jobs','Japanese title and number',
       'signal14/wait15/signal3/signal0/return08','map draw and resource setup','unrelated fades'],
      'explicit_superseded_fade_operands':[['eff',0x184c],['boot',0x14a7]],
      'runtime_verified':False}

def transformed_copy(boot,eff):
    patches,facts=plan(boot,eff)
    out={'boot':bytearray(boot),'eff':bytearray(eff)}
    for owner,off,pre,post in patches:out[owner][off:off+3]=post
    for owner,original in [('boot',boot),('eff',eff)]:
        expected={off+i for name,off,_,_ in patches if name==owner for i in range(3)}
        need(len(out[owner])==len(original) and {i for i,(a,b) in enumerate(zip(original,out[owner])) if a!=b}==expected,'Exact six-byte delta')
    return bytes(out['boot']),bytes(out['eff']),facts
