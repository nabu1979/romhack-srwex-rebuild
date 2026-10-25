"""EX-only authored music component. Private output; no media patch or execution.
Addresses below are independently identified EX contracts, not a title delta.
"""
import argparse,hashlib,json,struct
from pathlib import Path
import assembler as m, chunk_bridge, shared_pool
BOOT_SHA='9cdc5cd2a63540d62a8f9c2edaa837eea6e06fb30580777a989f393f1e106f7b'
ALLOC=0x80051844
ALLOC_CALLS=[0x80051924,0x80051e80,0x800520bc,0x800521f0,0x80052444]
READ=0x80051900
READ_CALLS=[0x800505b0,0x8004eca8]
# Proposed standalone regions, not permission to integrate without whole-core review.
POOL_CODE=0x80208000;CODE=0x8020c000;OBSERVER=0x8020d000;INIT=0x8020d100
META=0x80210000;STATE=0x80214000;GEN=0x80214100;PAYLOAD=0x80300000

def need(x,msg):
 if not x:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def jal(pc):return 0x0c000000|((pc>>2)&0x3ffffff)
def observer(base=OBSERVER,generations=GEN):
 a=m.Assembler(base);a.add('sp','sp',-32);a.sw('ra',16,'sp');a.j(ALLOC,True);a.nop()
 # Preserve post-original volatile values; only generation metadata is added.
 a.sw('t0',20,'sp');a.sw('t1',24,'sp');a.i(11,'t0','v0',8,'sltiu');a.b(4,'t0','zero','ret');a.nop()
 a.shift(0,'t0','v0',2,'sll');a.li('t1',generations);a.rr(33,'t0','t0','t1','addu');a.lw('t1',0,'t0');a.nop();a.add('t1','t1',1);a.sw('t1',0,'t0');a.b(5,'t1','zero','ret');a.nop();a.li('t0',STATE+76);a.li('t1',1);a.sw('t1',0,'t0')
 a.label('ret');a.lw('t0',20,'sp');a.lw('t1',24,'sp');a.lw('ra',16,'sp');a.nop();a.add('sp','sp',32);a.jr('ra');a.nop();return a.finish()
def emit(raw):
 need(sha(raw)==BOOT_SHA,'Exact EX BOOT')
 def word(pc):return struct.unpack_from('<I',raw,pc-0x80010000+2048)[0]
 calls=[0x80010000+i-2048 for i in range(2048,len(raw)-3,4) if struct.unpack_from('<I',raw,i)[0]==jal(ALLOC)]
 need(calls==ALLOC_CALLS,'All EX direct allocator calls identified')
 po=shared_pool.emit(POOL_CODE,META,PAYLOAD);br=chunk_bridge.emit(CODE,STATE,po['entries'],GEN);ob=observer()
 need(POOL_CODE+len(po['code'])<=CODE and CODE+len(br['code'])<=OBSERVER and OBSERVER+len(ob)<=INIT,'Disjoint code')
 a=m.Assembler(INIT);a.add('sp','sp',-24);a.sw('ra',20,'sp');a.j(po['entries']['init'],True);a.nop()
 for n,(lo,hi) in enumerate([(STATE,STATE+80),(GEN,GEN+32)]):
  a.li('t0',lo);a.li('t1',hi);a.label('clear'+str(n));a.sw('zero',0,'t0');a.add('t0','t0',4);a.b(5,'t0','t1','clear'+str(n));a.nop()
 a.lw('ra',20,'sp');a.nop();a.add('sp','sp',24);a.jr('ra');a.nop();init=a.finish()
 patches=[]
 for pc in ALLOC_CALLS+READ_CALLS:
  target=ALLOC if pc in ALLOC_CALLS else READ;need(word(pc)==jal(target),'JAL preimage')
  patches.append([pc,word(pc),jal(OBSERVER if pc in ALLOC_CALLS else br['entries']['read'])])
 for pc,pre,new in [(0x80053b9c,0x2403008a,0x08000000|((br['entries']['completed']>>2)&0x3ffffff)),(0x80053ba0,0xac430000,0)]:
  need(word(pc)==pre,'Completion preimage');patches.append([pc,pre,new])
 parts=[('pool',POOL_CODE,po['code']),('bridge',CODE,br['code']),('generation_observer',OBSERVER,ob),('init',INIT,init)]
 report={'schema':'ex-music-component-v1','boot_sha256':BOOT_SHA,'patches':patches,'init_entry':INIT,'parts':[{'name':n,'base':b,'end':b+len(c),'sha256':sha(c)} for n,b,c in parts],'pool_metadata':[META,META+shared_pool.META_BYTES],'state':[STATE,STATE+80],'generations':[GEN,GEN+32],'payload':[PAYLOAD,PAYLOAD+shared_pool.PAYLOAD_BYTES],'whole_core_layout_reviewed':False,'runtime_verified':False,'media_modified':False,'scope':'two EX music raw reads; original lowRAM, SDK, images preserved','allocation_observer_scope':'five direct calls in pinned BOOT; no claim about arbitrary external native code'}
 return parts,report,po,br
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--boot',type=Path,required=True);p.add_argument('--out',type=Path,required=True);x=p.parse_args();need(not x.out.exists() and 'private' in x.out.absolute().parts,'Fresh private output');parts,report,_,_=emit(x.boot.read_bytes());x.out.mkdir(parents=True)
 for n,base,code in parts:(x.out/(n+'.bin')).write_bytes(code)
 (x.out/'COMPONENT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
