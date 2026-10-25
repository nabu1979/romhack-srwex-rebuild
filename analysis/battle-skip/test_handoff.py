# SPDX-License-Identifier: MIT
"""Synthetic full request→calc→D0→postlude→drain→commit→prompt lifecycle.
Only self-authored callback machine code executes; original game and display
APIs are explicit tiny stubs, not claimed as runtime verification.
"""
import json
import input_issuer as inp,control_component as ctl,lifecycle_component as life
from mips_model import Machine,words
from assembler import Assembler
S=0x80216000;R=0x80216100;PREP=0x80202000;STEP=0x80202100;STOP=0x80000080
ib,_,il=inp.emit(0x80200800,S,receipt=R)
cb,_,cl=ctl.emit(0x80201000,S,receipt=R,prepare=PREP)
lb,_,ll=life.emit(0x80200000,R,STEP,S)
code=words(ib,0x80200800)|words(cb,0x80201000)|words(lb,0x80200000)
code.update({ctl.CALC:0x24026001,ctl.CALC+4:0x03E00008,ctl.CALC+8:0,life.COMMIT:0x24026001,life.COMMIT+4:0x03E00008,life.COMMIT+8:0,PREP:0x24020001,PREP+4:0x03E00008,PREP+8:0})
r=[0]*32;r[29]=0x801F0000;r[31]=STOP;m=Machine(code,il['player'],r)
for p in range(S,S+ctl.STATE_BYTES,4):m.put(p,0)
m.put(0x80133FBC,0,1);m.put(0x80133FBD,0,1)
m.put(R,0);m.put(ctl.DEPTH,15);m.put(ctl.OPERAND,inp.PLAYER_OPERAND)
for i in range(16):m.put(ctl.PREFIX+4*i,0x80012000+4*i)
m.put(ctl.PREFIX+14*4,inp.PLAYER_RETURNS[1]);m.put(inp.MENU,10,1);m.put(inp.SELECTION+10,0,1);m.put(inp.REMAP,0,1)
m.put(inp.CURRENT,0,2);m.put(inp.REPEAT,0,2)
def run(entry,stops):
 m.pc=entry;m.next_pc=entry+4;m.r[31]=STOP
 for _ in range(3000):
  if m.pc in stops:return m.pc
  m.step()
 raise AssertionError('nontermination')
run(il['player'],[0x800647BC]);assert m.get(S)==7
m.put(inp.CURRENT,0x80,2);m.put(inp.REPEAT,0x80,2);m.r[4]=0x80;m.r[5]=0
run(il['player'],[0x800647BC]);assert m.get(S)==3 and m.get(S+ctl.ADMISSION)==0
m.put(ctl.OPERAND,ctl.CALC_OPERAND);run(cl['calculation'],[STOP]);assert m.get(S)==1 and m.get(R)==1
for addr in [0x80134018,0x80134020]:m.put(addr,2,2)
m.put(ctl.OPERAND,ctl.D0_OPERAND);m.r[2]=0;assert run(cl['d0_gate'],[ctl.D0_TRUE,ctl.D0_FALSE])==ctl.D0_TRUE
assert m.get(S)==0 and m.get(R)==2
# Model original shared postlude resource change. Wrapper must never undo it.
m.put(0x8019A018,123,2);m.put(ctl.OPERAND,life.COMMIT_OPERAND);m.put(ctl.DEPTH,16);m.put(ctl.PREFIX+15*4,life.NESTED_RETURN)
for phase,ret in [(3,0),(4,1)]:
 a=Assembler(STEP);a.li('t0',R);a.li('t1',phase);a.sw('t1',0,'t0');a.li('v0',ret);a.jr('ra');a.nop();m.code.update(words(a.finish(),STEP))
 run(ll['commit'],[STOP]);assert m.get(R)==(3 if ret==0 else 5)
assert m.executed.count(ctl.CALC)==1 and m.executed.count(life.COMMIT)==1
assert m.get(0x8019A018,2)==123 and not m.load_hazards
# Next authenticated prompt clears only consumed receipt, then can rearm.
m.put(ctl.OPERAND,inp.PLAYER_OPERAND);m.put(ctl.DEPTH,15);m.put(inp.CURRENT,0,2);m.put(inp.REPEAT,0,2);m.r[4]=0;m.r[5]=0
run(il['player'],[0x800647BC]);assert m.get(R)==0 and m.get(S)==7
print(json.dumps({'schema':'ex-synthetic-full-handoff-v1','passed':True,'original_calc_stub_calls':1,'original_commit_stub_calls':1,'postlude_resource_preserved':True,'depth15_plus_nested16':True,'native_game_runtime_verified':False,'display_and_admission_are_stubs':True,'media_changed':False},indent=2))
