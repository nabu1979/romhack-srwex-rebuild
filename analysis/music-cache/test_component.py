"""Emitted bridge + actual original caller/allocator/completion instructions.
Private BOOT input required. Synthetic payload; CD/DMA and SDK not executed.
"""
from pathlib import Path
import sys,json,hashlib
from collections import defaultdict
import chunk_bridge as b, shared_pool as p, mips_model as m, build_component as builder
ROOT=Path(__file__).resolve().parents[2]
BASE=builder.CODE;STATE=builder.STATE;GEN=builder.GEN;S=0x8014e3c0;JOB=0x8014e1b0;WORK=0x80148c60;END=0x8ffffff0
raw=Path(__import__('os').environ.get('SRWEX_BOOT', str(ROOT/'private/original-identity/BOOT.bin'))).read_bytes()
parts,manifest,po,br=builder.emit(raw)
code={}
for name,base,blob in parts:code.update(m.words(blob,base))
for lo,hi in [(0x800504a0,0x80050614),(0x80051844,0x800519c8),(0x8004ec74,0x8004ecf0),(0x80053b78,0x80053bb8),(0x80054118,0x80054184)]:code.update(m.words(raw[lo-0x80010000+2048:hi-0x80010000+2048],lo))
for pc,old,new in manifest['patches']:
 if pc in code:code[pc]=new
# No new HI/LO mutation in synchronous observer or shared allocator.
for w in m.words(br['code'],BASE).values():assert not ((w>>26)==0 and (w&63) in (17,19,24,25,26,27))
c=m.Machine(code,BASE,[0]*32);c.memory=defaultdict(int);read_calls=0

def run(pc,args=(),stack=(),stop=END,setup=True,limit=3000000):
 global read_calls
 if setup:
  c.r[29]=0x801ff000;c.r[31]=END
  for i in range(4):c.r[4+i]=args[i] if i<len(args) else 0
  for i,x in enumerate(stack):c.put(c.r[29]+16+4*i,x)
 c.pc=pc;c.next_pc=pc+4;c.pending_load=None
 while c.pc!=stop and limit:
  limit-=1
  if c.pc==0x80051900:read_calls+=1
  c.step()
 assert limit,hex(c.pc)
 assert not c.load_hazards,c.load_hazards
 return c.r[2]

run(builder.INIT)
for i in range(8):c.put(JOB+36*i,0x80)
c.put(WORK+20,7);c.put(WORK+12,1)
c.put(0x80116dc8,0x801e0000)

def first(offset,length):
 c.put(0x801e0000,offset);c.put(0x801e0004,offset+length-4)
 saved=list(c.r[16:24]);assert run(0x800504a0,(0,0x801c0000,0x30000))==1
 assert c.r[16:24]==saved and c.r[29]==0x801ff000
 return c.get(S)

def complete(job,pattern):
 ptr=JOB+36*job;dst=c.get(ptr+28);n=(c.get(ptr+24)+2047)&~2047
 payload=bytes((i*13+pattern)&255 for i in range(n))
 for i,v in enumerate(payload):c.put(dst+i,v,1)
 c.put(WORK+8,job);old_count=c.get(WORK+4)
 c.r[16:24]=[0x11110000+i for i in range(8)];saved=list(c.r[16:24]);sp=c.r[29]
 run(0x80053b78,stop=0x80053dc4,setup=False)
 assert c.get(ptr)==0x8a and c.get(WORK+4)==old_count-1
 assert c.r[16:24]==saved and c.r[29]==sp
 return payload

a=first(500,4000);assert a<8 and c.get(S+280)==0x801c0000 and c.get(S+284)==0x30000
pa=complete(a,19);stateA=[c.get(S+x) for x in (280,284,288,292,296,300)]
bb=first(10000,7000);pb=complete(bb,71)
assert read_calls==2
# Replay A: sector-rounded padding as well as logical bytes must be restored.
for i in range(len(pa)):c.put(0x801c0000+i,0xee,1)
assert first(500,4000)==8 and read_calls==2
assert bytes(c.get(0x801c0000+i,1) for i in range(len(pa)))==pa
assert [c.get(S+x) for x in (280,284,288,292,296,300)]==stateA
# Actual original 55A04 caller instructions: destination includes live leftover.
def second(offset,n,leftover,dstbase=0x801c0000):
 c.r[29]=0x801ff000;c.r[16]=S;c.r[17]=0x80150000;c.r[18]=0x10000
 c.r[5]=0x6006;c.put(S+280,dstbase);c.put(S+288,offset);c.put(S+296,n);c.put(S+308,leftover);c.put(S+292,n+2048);c.put(S+12,0x01030000);c.put(S+20,S+24);c.put(S+24,0x01030000)
 run(0x8004ec74,stop=0x8004eedc,setup=False)
 return c.get(S)
j=second(0x40000,4097,2048);assert j<8 and c.get(JOB+36*j+28)==0x801c0800
pc=complete(j,43);count=read_calls
assert second(0x40000,4097,2048)==8 and read_calls==count
assert bytes(c.get(0x801c0800+i,1) for i in range(len(pc)))==pc
# Same file offset, different logical request is a separate key.
j=second(0x40000,2048,0);assert j<8 and read_calls==count+1
# A failed/uncompleted job never publishes; no new pool pin is held.
assert c.get(STATE)==1
j2=second(0x40000,2048,0);assert j2<8 and read_calls==count+2
# Wrong generation cannot publish even if a different job reaches success seam.
g=c.get(GEN+4*j2);c.put(GEN+4*j2,g+1);complete(j2,99)
assert second(0x40000,2048,0)<8 and read_calls==count+3
# Unaligned offset / unbounded destination preserve original read, no capture.
for off,n,left in [(0x40001,2048,0),(0x50000,0x30000,2048)]:
 before=read_calls;j=second(off,n,left);assert j<8 and read_calls==before+1 and c.get(STATE)==0
before=read_calls;assert second(0x50000,2048,0,0xfffff800)<8 and read_calls==before+1 and c.get(STATE)==0
# Queue-busy hit is deliberately not allowed to overtake pending original I/O.
before=read_calls;assert first(500,4000)<8 and read_calls==before+1
# Synthetic test cleanup: all pending jobs finish before the later idle lookup.
c.put(WORK+4,0);c.put(0x8011d8a4,0)
# SDK DMA busy independently forbids an otherwise eligible idle-queue hit.
c.put(0x8011d8a4,1);before=read_calls;assert first(500,4000)<8 and read_calls==before+1
c.put(WORK+4,0);c.put(0x8011d8a4,0)
# Published cache bytes remain immutable after original low-RAM consumers mutate.
for i in range(len(pa)):c.put(0x801c0000+i,0x55,1)
assert first(500,4000)==8
assert bytes(c.get(0x801c0000+i,1) for i in range(len(pa)))==pa
# Differential actual caller: original enqueue vs cached completion differ only
# in job ID and physical I/O; all original sound state fields remain identical.
def differential(fn):
 global read_calls
 mem=dict(c.memory);regs=list(c.r);oldreads=read_calls;newword=c.code[0x800505b0];newword2=c.code[0x8004eca8]
 c.code[0x800505b0]=c.code[0x8004eca8]=0x0c000000|((0x80051900>>2)&0x3ffffff)
 originaljob=fn();expected=[c.get(S+i,1) for i in range(4,336)]
 c.memory=defaultdict(int,mem);c.r[:]=regs;read_calls=oldreads;c.code[0x800505b0]=newword;c.code[0x8004eca8]=newword2
 cachedjob=fn();assert originaljob<8 and cachedjob==8
 assert [c.get(S+i,1) for i in range(4,336)]==expected
differential(lambda:first(500,4000))
differential(lambda:second(0x40000,4097,2048))
# Generation overflow permanently disables cache until cold init, avoiding ABA.
for i in range(8):c.put(JOB+36*i,0x80);c.put(GEN+4*i,0xffffffff)
c.put(WORK+20,7);c.put(WORK+4,0)
j=first(0x70000,2048);assert j<8 and c.get(STATE+76)==1
complete(j,29);before=read_calls
assert first(500,4000)<8 and read_calls==before+1
report=dict(status='PASS',bridge_bytes=len(br['code']),actual_first_and_subsequent_caller=True,actual_allocator_and_generation_observer=True,actual_original_completion_count_once=True,A_B_A_read_calls=2,sector_padding_exact=True,original_low_RAM_fields_and_callee_saved_preserved=True,incomplete_and_stale_no_publish=True,unsupported_original_read=True,original_SDK_copy_open_close_poll_unmodified=True,queued_read_not_overtaken=True,SDK_busy_and_destination_wrap_fallback=True,actual_caller_differential_sound_fields_equal=True,generation_overflow_disables_cache=True,game_execution=False,CD_DMA_SPU_execution=False,original_payload='synthetic only',source_scope='actual private caller/allocator/completion; no audio validation')
print(json.dumps(report,indent=2));None # Test report is printed; keep repository free of private test artifacts.
