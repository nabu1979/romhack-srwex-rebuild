# SPDX-License-Identifier: MIT
"""Synthetic instruction tests only; does not execute game code/media."""
import json,struct,sys,hashlib
from pathlib import Path
from control_component import *
from mips_model import Machine,words
BASE=0x80201000;STATE=0x80216000;STOP=0x80000080;RECEIPT=0x80216100;PREPARE=0x80202000
blob,rows,labels=emit(BASE,STATE,receipt=RECEIPT,prepare=PREPARE)

def machine(entry,phase=1,depth=2,operand=D0_OPERAND,flags=(2,3),v0=0):
 r=[0x100+i for i in range(32)];r[29]=0x801F0000;r[31]=STOP;r[2]=v0
 m=Machine(words(blob,BASE),entry,r)
 m.put(STATE,phase);m.put(STATE+4,depth);m.put(STATE+GENERATION,123);m.put(STATE+ADMISSION,1)
 m.put(0x80133FBC,0,1);m.put(0x80133FBD,0,1);m.put(STATE+84,0);m.put(STATE+92,0)
 m.put(OPERAND,operand);m.put(DEPTH,depth)
 m.put(RECEIPT,1 if phase==1 else 0);m.put(RECEIPT+4,123);m.put(RECEIPT+8,depth)
 for i in range(MAX_DEPTH):m.put(STATE+8+i*4,0x80010000+4*i);m.put(PREFIX+4*i,0x80010000+4*i);m.put(RECEIPT+12+i*4,0x80010000+4*i)
 for p,f in zip([0x80134018,0x80134020],flags):m.put(p,f,2)
 return m,r

def run(m,stops):
 for _ in range(2500):
  if m.pc in stops:return m.pc
  m.step()
 raise AssertionError('model did not terminate')

cases=[]
for depth in [1,2,6,8,15]:
 for f in ALLOWED_FLAGS:
  m,r=machine(labels['d0_gate'],depth=depth,flags=(f,f));end=run(m,[D0_TRUE,D0_FALSE])
  assert end==D0_TRUE and m.get(STATE)==0 and m.get(STATE+ADMISSION)==0
  assert m.r==[0]+r[1:] and not m.load_hazards
  assert all(STATE<=p<STATE+STATE_BYTES or RECEIPT<=p<RECEIPT+256 or r[29]-40<=p<r[29] for p,_,_ in m.writes)
  cases.append('accepted ordinary flags with bounded dynamic prefix')
for name,edit in [
 ('zero depth',lambda m:m.put(DEPTH,0)),('overdepth',lambda m:m.put(STATE+4,16)),
 ('wrong operand',lambda m:m.put(OPERAND,0x80011E69)),('prefix mismatch',lambda m:m.put(PREFIX,4)),
 ('no token',lambda m:m.put(STATE+GENERATION,0)),('no admission',lambda m:m.put(STATE+ADMISSION,0)),
 ('unsupported flag',lambda m:m.put(0x80134020,0x80,2)),('unknown phase',lambda m:m.put(STATE,7))]:
 for orig in [0,1]:
  m,r=machine(labels['d0_gate'],v0=orig);edit(m);end=run(m,[D0_TRUE,D0_FALSE])
  assert end==(D0_TRUE if orig else D0_FALSE) and m.r==[0]+r[1:] and not m.load_hazards
  cases.append(name)
# Original calculation is substituted by a minimal model stub. This proves
# callback ABI/call count/receipt behavior, NOT original game computation.
for name,edit,expected in [('valid',lambda m:None,1),('bad entry',lambda m:m.put(OPERAND,4),0),('bad prefix',lambda m:m.put(PREFIX,4),0),('prepare rejection',lambda m:m.code.update({PREPARE:0x24020000}),0)]:
 m,r=machine(labels['calculation'],phase=3,operand=CALC_OPERAND)
 m.code.update({CALC:0x24026001,CALC+4:0x03e00008,CALC+8:0,PREPARE:0x24020001,PREPARE+4:0x03e00008,PREPARE+8:0});edit(m)
 assert run(m,[STOP])==STOP and m.get(STATE)==expected
 assert m.executed.count(CALC)==1 and not m.load_hazards
 want=[0]+r[1:];want[2]=0x6001
 assert m.r==want,(name,m.r,want)
 cases.append('calculation '+name)
# Source-proven EX defend/evasion modes: counter is empty, primary mode only.
for cmd,mode in [(0xFC,0x20),(0xFD,0x30)]:
 for f in ALLOWED_FLAGS:
  m,r=machine(labels['d0_gate'],flags=(0,f|mode));m.put(0x80133FBD,cmd,1);m.put(STATE+84,cmd);m.put(0x8013401A,0,2);m.put(0x8013401C,0,2)
  assert run(m,[D0_TRUE,D0_FALSE])==D0_TRUE and m.r==[0]+r[1:] and not m.load_hazards
  cases.append('command-mode exact')
for name,edit in [('changed actual primary',lambda m:m.put(0x80133FBC,1,1)),('changed actual counter',lambda m:m.put(0x80133FBD,1,1)),('special primary',lambda m:(m.put(0x80133FBC,0xFB,1),m.put(STATE+92,0xFB))),('nonempty defensive counter',lambda m:(m.put(0x80133FBD,0xFD,1),m.put(STATE+84,0xFD))),('defensive missing mode',lambda m:(m.put(0x80133FBD,0xFC,1),m.put(STATE+84,0xFC),m.put(0x80134018,0,2),m.put(0x8013401A,0,2),m.put(0x8013401C,0,2)))]:
 m,r=machine(labels['d0_gate']);edit(m);assert run(m,[D0_TRUE,D0_FALSE])==D0_FALSE and m.r==[0]+r[1:] and not m.load_hazards;cases.append(name)
# Original EX FB no-attack must carry a completely empty eight-byte result.
for dirty in [None,*range(8)]:
 m,r=machine(labels['d0_gate'],flags=(0,3));m.put(0x80133FBD,0xFB,1);m.put(STATE+84,0xFB);m.put(0x80134018,0);m.put(0x8013401C,0)
 if dirty is not None:m.put(0x80134018+dirty,1,1)
 assert run(m,[D0_TRUE,D0_FALSE])==(D0_TRUE if dirty is None else D0_FALSE) and m.r==[0]+r[1:] and not m.load_hazards
 cases.append('FB empty full record' if dirty is None else 'FB nonempty byte rejected')
report={'schema':'ex-uninstalled-control-synthetic-tests-v1','cases':len(cases),'passed':True,'sha256':hashlib.sha256(blob).hexdigest(),'bytes':len(blob),'media_changed':False,'game_runtime_verified':False,'input_issuer_implemented':True,'gameplay_admission_implemented':False,'display_implemented':False}
print(json.dumps(report,indent=2))
