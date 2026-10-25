# SPDX-License-Identifier: MIT
"""Read-only source preimages and scalar native-ramp checks; no game execution."""
import sys,json
from pathlib import Path
import title_fade_candidate as f
if __name__=='__main__':
 b=Path(sys.argv[1]).read_bytes();e=Path(sys.argv[2]).read_bytes();nb,ne,report=f.transformed_copy(b,e)
 assert len(nb)==len(b) and len(ne)==len(e)
 for kind in (0x46,0x47):
  a,c=f.ramp(16,kind),f.ramp(64,kind);assert len(a)==16 and len(c)==4 and a[-1]==c[-1]
  assert c==a[3::4]
 for src in ('boot','eff'):
  x=bytearray(b if src=='boot'else e);x[0]^=1
  try:f.plan(bytes(x)if src=='boot'else b,bytes(x)if src=='eff'else e)
  except ValueError:pass
  else:raise AssertionError('Wrong original accepted')
 print(json.dumps({'source_preimages':'PASS','scalar_ramps':'PASS','changed_boot_bytes':2,'changed_map_bytes':1,'game_execution':False,'unintegrated':True}))

 # Execute original native update paths with synthetic palette memory. Shared
 # routines and game renderer are not executed; palette entries are zero.
 import importlib.util,struct
 from collections import defaultdict
 p=Path(__file__).resolve().parents[1]/'music-cache/mips_model.py'
 spec=importlib.util.spec_from_file_location('title_fade_model',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 code=m.words(b[0x800d3050-0x8000f800:0x800d33fc-0x8000f800],0x800d3050)
 END=0x8ffffff0
 for kind in (0x46,0x47):
  for step in (16,64):
   mem=defaultdict(int);values=[];state=2 if kind==0x46 else 1
   for turn in range(256//step):
    q=m.Machine(code,0x800d3050 if kind==0x46 else 0x800d3244,[0]*32);q.memory=mem
    q.r[29]=0x801ff000;q.r[31]=END
    if turn==0:
     q.put(0x80133eb0,state);q.put(0x8014d710,0x2001);q.put(0x8014d712,256 if kind==0x46 else 0,2)
     q.put(0x80133e88,0x80100000);q.put(0x80100001,step,1)
    budget=100000
    while q.pc!=END and budget:q.step();budget-=1
    assert budget and not q.load_hazards
    values.append(q.get(0x8014d712,2));assert q.r[29]==0x801ff000
   assert values==f.ramp(step,kind)
   assert q.get(0x8014d710)&0x2000==0
   if kind==0x46:assert q.r[2]==0x6002
   else:
    assert q.get(0x80133eb0)==2 and q.get(0x8014d710)&1==0
 print('PASS original emitted MIPS ramps at 16/64: endpoints, flags, phase and stack preserved')
 # Actual original queue dispatch return for first/repeated effect63, with
 # one or multiple queued effects, selects the same authenticated title entry.
 dc=m.words(b[0x8009dab8-0x8000f800:0x8009dbdc-0x8000f800],0x8009dab8)
 for repeat in (False,True):
  for count in (1,2):
   q=m.Machine(dc,0x8009dab8,[0]*32);q.memory=defaultdict(int);q.r[31]=END;q.r[28]=0x80133c00
   q.put(0x8014e978+6,0x3f,2);q.put(q.r[28]+894,0x3f if repeat else 0,1);q.put(q.r[28]+1014,count,2)
   q.put(0x80133e88,0x801c0031);n=300
   while q.pc!=END and n:q.step();n-=1
   assert n and not q.load_hazards
   entry=0x31+(q.r[2]&0xfff)
   assert entry==0x12e+2*repeat and entry+struct.unpack_from('<h',e,entry)[0]==0x751
 print('PASS original queue dispatcher: first/repeat and one/multiple effect63 routes select title751')
