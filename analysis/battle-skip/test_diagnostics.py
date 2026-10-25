# SPDX-License-Identifier: MIT
"""Synthetic emitted-MIPS diagnostic ABI/state tests; no game execution."""
import sys,importlib.util
from pathlib import Path
from collections import defaultdict
sys.dont_write_bytecode=True
import diagnostics as d
p=Path(__file__).resolve().parents[1]/'music-cache/mips_model.py'
s=importlib.util.spec_from_file_location('diag_model',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
x=d.emit();ENTRY=0x802f0000;END=0x8ffffff0
mem=defaultdict(int)
def run(event,owner=0x80190000):
 a=d.m.Assembler(ENTRY);d.event(a,event,True);a.jr('ra');a.nop()
 code=m.words(x['code'],d.BASE);code.update(m.words(a.finish(),ENTRY))
 regs=[0]+[0x11100000+i for i in range(1,32)];regs[29]=0x801fe000;regs[31]=END
 q=m.Machine(code,ENTRY,regs.copy());q.memory=mem
 for addr,val in [(0x80133C4C,owner),(0x80216048,7),(0x80133E88,0x80011E66),(0x80133EA8,3),(0x80153C4C,0x8005511c)]:q.put(addr,val)
 if 0x80000000<=owner<=0x801fff5f:q.put(owner+160,0x44,1)
 for i,(addr,width) in enumerate([(0x8014b27c,4),(0x8014b280,4),(0x8014b2ba,2),(0x8014b340,2),(0x8014b2fa,2),(0x8014b298,2),(0x8014b266,2),(0x8014b380,2),(0x8014b29a,2),(0x8014b268,2),(0x80133c34,4)]):q.put(addr,0x120+i,width)
 for i in range(16):q.put(0x80148c18+i*4,0x80011000+i)
 for _ in range(3000):
  if q.pc==END:break
  q.step()
 else:raise AssertionError('termination')
 assert q.r==regs,(event,[(i,hex(v),hex(regs[i]))for i,v in enumerate(q.r)if v!=regs[i]])
 assert not q.load_hazards,q.load_hazards
 return q
q=run(0xB2);assert q.get(d.STATE)==0 # No accepted request, no diagnostics.
q=run(d.REJECT);assert q.get(d.STATE+92)==0
q=run(d.BEGIN);assert q.get(d.STATE)==d.MAGIC and q.get(d.STATE+8)==1
q=run(0xB2);assert q.get(d.STATE+12)==0xB2
q=run(d.REJECT);assert q.get(d.STATE+16)==0xB2 and q.get(d.STATE+92)==1
assert q.get(d.STATE+4)==2
assert [q.get(d.STATE+160+i*4) for i in range(11)]==[0x120+i for i in range(11)]
assert not any(q.get(d.STATE+i,1) for i in range(204,256))
assert q.get(d.STATE+20)==7 and q.get(d.STATE+32)==0x8005511c and q.get(d.STATE+56)==0x44
assert [q.get(d.STATE+96+i*4)for i in range(16)]==[0x80011000+i for i in range(16)]
frozen=bytes(q.get(d.STATE+i,1)for i in range(256))
for ev in (d.BEGIN,0x41,d.REJECT,d.COMPLETE,0xB3):
 q=run(ev);assert bytes(q.get(d.STATE+i,1)for i in range(256))==frozen
for owner in (0,0x7fffffff,0x801fff60,0xffffffff):
 mem.clear();run(d.BEGIN);run(0xB7);q=run(d.REJECT,owner);assert q.get(d.STATE+56)==0xffffffff
mem.clear();run(d.BEGIN);q=run(d.COMPLETE);assert q.get(d.STATE+8)==2 and q.get(d.STATE+16)==0
q=run(d.REJECT);assert q.get(d.STATE+16)==0
# Disabled instrumentation emits exactly zero words.
a=d.m.Assembler(ENTRY);d.event(a,0x12,False);assert a.finish()==b''
print('PASS diagnostic emitted-MIPS first-accept, first-failure stickiness, cold reset, bounded owner, all-register ABI, load-delay, and disabled emission; helper_bytes='+str(len(x['code'])))
