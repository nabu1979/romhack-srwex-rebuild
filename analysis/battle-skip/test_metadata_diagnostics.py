# SPDX-License-Identifier: MIT
"""Synthetic emitted-MIPS observation ABI/bounds/freeze; no game media."""
from pathlib import Path
import importlib.util,sys,json
from collections import defaultdict
sys.dont_write_bytecode=True
import metadata_diagnostics as d
p=Path(__file__).resolve().parents[2]/'implementation/loader/mips_model.py'
s=importlib.util.spec_from_file_location('ex_md_model',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
x=d.emit();END=0x8FFFFFF0;WRAP=0x80211000

def new():
 c=m.Machine(m.words(x['code'],d.BASE),d.BASE,[i*0x10203 for i in range(32)]);c.r[0]=0;c.memory=defaultdict(int)
 c.put(0x8014B27C,0x80100000);c.put(0x8014B280,0x80108000);c.put(0x8014B266,1024,2);c.put(0x8014B268,4096,2)
 for i in range(14336):c.put(0x80100000+i,(i*13)&255,1)
 for i in range(8192):c.put(0x80108000+i,(i*7)&255,1)
 c.put(0x80219000,7);c.put(0x80219024,0x801C0000);return c

def run(c,phase):
 a=d.m.Assembler(WRAP);d.event(a,phase,True);a.jr('ra');a.nop();code=a.finish();c.code.update(m.words(code,WRAP));c.pc=WRAP;c.next_pc=WRAP+4;c.pending_load=None;c.r[29]=0x801FF000;c.r[31]=END
 before=list(c.r);budget=2500000
 while c.pc!=END and budget:c.step();budget-=1
 assert budget and c.r==before and not c.load_hazards,(budget,c.load_hazards)

def at(c,a,n):return bytes(c.get(a+i,1) for i in range(n))

def suite():
 c=new();before=at(c,0x8014B260,0x208);run(c,1);p=d.SLOTS[0]
 assert c.get(p)==d.MAGIC and c.get(p+60)==1 and c.get(p+12)==7
 assert c.get(p+52)==14336 and c.get(p+56)==8192 and c.get(p+40)==0
 assert at(c,p+d.REGISTRY,0x208)==before
 assert at(c,p+d.DESCRIPTORS,14336)==at(c,0x80100000,14336)
 assert at(c,p+d.PALETTES,8192)==at(c,0x80108000,8192)
 c.put(0x8014B2C0,181,2);run(c,2);assert c.get(d.SLOTS[1]+60)==1
 pre=at(c,d.SLOTS[0],d.SLOT_BYTES);post=at(c,d.SLOTS[1],d.SLOT_BYTES)
 c.put(0x8021F010,0xB8);run(c,3)
 assert c.get(d.STATE)==d.FROZEN_MAGIC and at(c,d.SLOTS[2],d.SLOT_BYTES)==pre and at(c,d.SLOTS[3],d.SLOT_BYTES)==post
 assert c.get(d.SLOTS[4]+8)==3 and c.get(d.SLOTS[4]+d.REGISTRY+96,2)==181
 frozen=at(c,d.STATE,d.STATE_BYTES)
 for phase in (1,2,3):run(c,phase);assert at(c,d.STATE,d.STATE_BYTES)==frozen
 # All original lowRAM except the wrapper's own stack is read-only.
 assert at(c,0x8014B260,0x208)==at(c,d.SLOTS[4]+d.REGISTRY,0x208)
 for pointer,capacity,bit,offset in [(0x7FFFFFFE,1,1,24),(0x801FFFFE,2,1,24),(0x80100001,1,1,24),(0x80100000,1025,1,24),(0x80108000,4097,2,32),(0x80200000,1,2,32)]:
  c=new();c.put(0x8014B27C if bit==1 else 0x8014B280,pointer);c.put(0x8014B266 if bit==1 else 0x8014B268,capacity,2);run(c,1)
  assert c.get(p+40)&bit and c.get(p+(52 if bit==1 else 56))==0
 c=new();c.put(0x8014B266,0,2);c.put(0x8014B268,0,2);run(c,3)
 assert c.get(d.STATE)==d.FROZEN_MAGIC and c.get(d.SLOTS[2])==0 and c.get(d.SLOTS[3])==0 and c.get(d.SLOTS[4]+52)==0
 # Shared first-failure helper must call metadata freeze BEFORE compact publish.
 import diagnostics as compact
 cx=compact.emit(metadata=True);c=new();c.code.update(m.words(cx['code'],compact.BASE))
 for event in (compact.BEGIN,0xB8,compact.REJECT):
  a=d.m.Assembler(WRAP);compact.event(a,event,True);a.jr('ra');a.nop();c.code.update(m.words(a.finish(),WRAP))
  c.pc=WRAP;c.next_pc=WRAP+4;c.pending_load=None;c.r[29]=0x801FF000;c.r[31]=END;before=list(c.r);limit=2500000
  while c.pc!=END and limit:c.step();limit-=1
  assert limit and c.r==before and not c.load_hazards
 assert c.get(compact.STATE+16)==0xB8 and c.get(compact.STATE+92)==1 and c.get(d.STATE)==d.FROZEN_MAGIC
 a=d.m.Assembler(WRAP);d.event(a,1,False);assert a.finish()==b'' 
 return {'pass':True,'bytes':len(x['code']),'state_bytes':d.STATE_BYTES,'checks':'ABI, hazards, pre/post pairing, exact registry/table copies, firstfreeze, bounds/caps, unavailable pre/post, disabled'}
if __name__=='__main__':print(json.dumps(suite()))
