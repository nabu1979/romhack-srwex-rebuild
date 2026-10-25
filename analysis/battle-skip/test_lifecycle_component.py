# SPDX-License-Identifier: MIT
"""Finite synthetic handoff tests. API stubs do not establish admission.
Original VM yield proof is checked against BOOT separately by source contract.
"""
import hashlib,json
from control_component import Assembler,OPERAND,DEPTH,PREFIX,MAX_DEPTH
from lifecycle_component import emit,COMMIT,COMMIT_OPERAND,NESTED_RETURN
from mips_model import Machine,words
BASE=0x80200000;RECEIPT=0x80216100;STEP=0x80202000;STOP=0x80000080
blob,rows,labels=emit(BASE,RECEIPT,STEP,0x80216000)

def stub(result,newphase=None,mutateprefix=False,newgen=None):
 a=Assembler(STEP)
 if newphase is not None:a.li('t0',RECEIPT);a.li('t1',newphase);a.sw('t1',0,'t0')
 if newgen is not None:a.li('t0',RECEIPT);a.li('t1',newgen);a.sw('t1',4,'t0')
 if mutateprefix:a.li('t0',PREFIX);a.li('t1',123);a.sw('t1',0,'t0')
 a.li('v0',result);a.jr('ra');a.nop();return words(a.finish(),STEP)
def make(depth=1,phase=2):
 r=[0x100+i for i in range(32)];r[29]=0x801F0000;r[31]=STOP
 m=Machine(words(blob,BASE),labels['commit'],r);m.code.update({COMMIT:0x24026001,COMMIT+4:0x03e00008,COMMIT+8:0})
 m.put(RECEIPT,phase);m.put(RECEIPT+4,91);m.put(RECEIPT+8,depth)
 m.put(OPERAND,COMMIT_OPERAND);m.put(DEPTH,depth+1)
 for i in range(16):m.put(PREFIX+4*i,0x80012000+i*4);m.put(RECEIPT+12+4*i,0x80012000+i*4)
 if 0<=depth<16:m.put(PREFIX+depth*4,NESTED_RETURN)
 return m,r
def run(m):
 for _ in range(2500):
  if m.pc==STOP:return
  if m.pc==COMMIT:m.original_entry_v0=m.r[2]
  m.step()
 raise AssertionError('nontermination')
def check(m,r,original=False):
 run(m);assert not m.load_hazards
 assert m.executed.count(COMMIT)==int(original)
 if original:assert m.original_entry_v0==r[2],'original incoming v0 preserved'
 want=[0]+r[1:];want[2]=0x6001 if original else 0
 assert m.r==want,(m.r,want)
 return m
cases=0
for d in [1,6,15]:
 for val,ph,orig in [(0,3,False),(1,4,True),(2,2,True),(3,3,False),(1,3,False),(2,3,False),(9,2,False)]:
  m,r=make(d);m.code.update(stub(val,ph));check(m,r,orig)
  assert m.get(RECEIPT)==(5 if orig else 3 if val==0 else 6)
  cases+=1
for phase in [0,1]:
 m,r=make(phase=phase);check(m,r,True);cases+=1
for phase in [5,6,99]:
 m,r=make(phase=phase);check(m,r);cases+=1
for mutation in [lambda m:m.put(OPERAND,4),lambda m:m.put(DEPTH,1),lambda m:m.put(PREFIX,0x80013000),lambda m:m.put(PREFIX+4,0x80012000),lambda m:m.put(RECEIPT+4,0),lambda m:m.put(RECEIPT+8,16)]:
 m,r=make();mutation(m);m.code.update(stub(1,4));check(m,r)
 assert STEP not in m.executed and m.get(RECEIPT)==6;cases+=1
for args in [(1,4,True,None),(1,4,False,92)]:
 m,r=make();m.code.update(stub(*args));check(m,r);assert m.get(RECEIPT)==6;cases+=1
# Repeated cooperative calls: pending then restored then duplicate-consumed.
m,r=make(15);m.code.update(stub(0,3));check(m,r);assert m.get(RECEIPT)==3
m2,r2=make(15);m2.memory=dict(m.memory);m2.code.update(stub(1,4));check(m2,r2,True);assert m2.get(RECEIPT)==5
m3,r3=make(15);m3.memory=dict(m2.memory);m3.code.update(stub(1,4));check(m3,r3);assert STEP not in m3.executed
cases+=3
# Inactive consumed receipt must not stall a different native transaction.
for mutation in [lambda m:m.put(OPERAND,0x80012000),lambda m:m.put(DEPTH,3),lambda m:m.put(PREFIX,0x80013000),lambda m:m.put(PREFIX+4,0x80013004),lambda m:m.put(RECEIPT+4,0)]:
 m,r=make(phase=5);mutation(m);check(m,r,True)
 assert m.get(RECEIPT)==0 and STEP not in m.executed;cases+=1
# Root replay and quarantine: original table load retained, no lease rollback.
for phase,expect in [(0,0),(1,0),(5,0),(2,6),(3,6),(4,6),(6,6)]:
 m,r=make(phase=phase);m.pc=labels['root'];m.next_pc=m.pc+4
 m.put(0x800105F8,0x80010000);m.put(0x80216000,3);m.put(0x80216004,15);m.put(0x8021604C,1)
 for _ in range(200):
  if m.pc==0x80062958:break
  m.step()
 assert m.get(RECEIPT)==expect and m.get(0x80216000)==m.get(0x80216004)==m.get(0x8021604C)==0
 want=[0]+r[1:];want[2]=0x80010000;assert m.r==want and not m.load_hazards
 cases+=1
print(json.dumps({'schema':'ex-commit-lifecycle-synthetic-v1','cases':cases,'passed':True,'bytes':len(blob),'sha256':hashlib.sha256(blob).hexdigest(),'display_is_stub':True,'gameplay_admission_is_stub':True,'runtime_verified':False,'media_changed':False},indent=2))
