# SPDX-License-Identifier: MIT
"""Synthetic emitted EX MIPS only. Original task functions are explicit stubs."""
import importlib.util,json,sys
from pathlib import Path
from collections import defaultdict
sys.dont_write_bytecode=True
import native_display as n
s=importlib.util.spec_from_file_location('ex_display_model',Path(__file__).resolve().parents[2]/'implementation/loader/mips_model.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
BASE=n.CODE_BASE;STATE=n.STATE_BASE;PAYLOAD=n.PAYLOAD_BASE;CONTROL=0x80216000;RECEIPT=0x80216100;END=0x8ffffff0
BANK_VALID=0x80205f00;ROOTS_VALID=0x80205f10
x=n.emit(bank_valid=BANK_VALID,roots_valid=ROOTS_VALID)
class CPU(m.Machine):
 def step(self):
  w=self.code[self.pc]
  if w>>26==0 and w&63 in (4,6):
   assert self.pending_load is None
   rs,rt,rd=(w>>21)&31,(w>>16)&31,(w>>11)&31
   self.r[rd]=((self.r[rt]<<(self.r[rs]&31)) if w&63==4 else self.r[rt]>>(self.r[rs]&31))&0xffffffff
   self.pc,self.next_pc=self.next_pc,self.next_pc+4;return
  super().step()
def fresh(flags=3,damage=12,bank=0x801c0000):
 c=CPU(m.words(x['code'],BASE),BASE,[0]*32);c.memory=defaultdict(int)
 for addr,w in c.code.items():c.put(addr,w)
 values={0x8014b274:0x80190a1c,0x8014b278:0x8019001c,0x80122758:0x80122718,0x80122754:0x80100c98,0x80133c3c:0x8019a068,0x8011a918:0x1ff,0x8014e30f:0x80,0x8014b270:0x8018661c,0x8014b262:64,0x8014b264:64,0x8014ebc8:0x200,0x80133c4c:0x80100000,0x8014b27c:0x8018e41c,0x8014b280:0x8018d41c,0x8014b340:96,0x80133c34:0x8019c000,0x80133c38:0x8019a218,0x80133c44:0x8019ac28}
 for addr,v in values.items():c.put(addr,v)
 for off,v in [(160,199),(56,199),(6,512),(288,272),(58,976),(8,2048)]:c.put(0x8014b260+off,v,2)
 c.put(0x80133fbc,1,1);c.put(0x80133fbd,1,1)
 c.put(0x80133f0c,0,1);c.put(0x80133f0d,1,1)
 for i in range(2):
  c.put(0x8019a218+16*i+2,i,1);c.put(0x8019a218+16*i+8,255,1);c.put(0x8019ac28+30*i+22,100,2)
 for i in range(512):c.put(0x8014b468+i,(i*7)%251,1)
 for i in range(32):c.put(0x8014b468+16*i+1,255,1)
 c.put(0x80134020,flags,2);c.put(0x80134022,damage,2);c.put(0x80134024,damage,2)
 for i in range(2560):c.put(0x8018661c+i,(i*6)&254,1)
 for i in range(64):c.put(0x8018661c+40*i,0)
 for i in range(838):c.put(PAYLOAD+i,i&255,1)
 for offset,count in [(0,17),(782,4)]:
  for i in range(count):c.put(PAYLOAD+offset+14*i+12,0,2)
 for off in range(2,157,14):c.put(PAYLOAD+off,16,2)
 for off in (658,690,722):c.put(PAYLOAD+off,0xffbd,2)
 c.put(0x8014b2ba,0xffff,2);c.put(0x8014b2fa,0,2)
 c.put(CONTROL,3);c.put(CONTROL+4,2);c.put(CONTROL+72,7);c.put(CONTROL+84,1);c.put(CONTROL+92,1)
 c.put(RECEIPT,1);c.put(RECEIPT+4,7);c.put(RECEIPT+8,2)
 for i in range(16):c.put(CONTROL+8+i*4,0x80011000+i*4);c.put(RECEIPT+12+i*4,0x80011000+i*4)
 c.put(n.CAPTURE+n.SOURCE_BASE_OFFSET,bank);c.put(n.CAPTURE+n.BANK_BASE_OFFSET,n.RENDER_BASE);c.put(n.CAPTURE+n.RENDER_EPOCH_OFFSET,4)
 for off,v in [(0,4),(4,1),(8,1),(32,4)]:c.put(n.CAPTURE+off,v)
 return c

def run(c,entry):
 c.pc=x['entries'][entry];c.next_pc=c.pc+4;c.pending_load=None;c.r[4]=CONTROL if entry=='prepare'else RECEIPT;c.r[5]=RECEIPT;c.r[29]=0x801ff000;c.r[31]=END
 saved=list(c.r[16:24]);limit=400000
 while c.pc!=END and limit:
  limit-=1
  if c.pc==0x80058134:
   ptr=c.r[4]
   for i in range(40):c.put(ptr+i,0,1)
   c.put(ptr+12,256,2);c.put(ptr+14,256,2)
   c.pc=c.r[31];c.next_pc=c.pc+4
  elif c.pc==n.DRAW_SYNC:
   c.sync_calls=getattr(c,'sync_calls',0)+1
   if getattr(c,'sync_mutate',None):c.sync_mutate(c)
   c.r[2]=getattr(c,'sync_result',0);c.pc=c.r[31];c.next_pc=c.pc+4
  elif c.pc in (BANK_VALID,ROOTS_VALID):
   c.r[2]=0 if getattr(c,'invalid_bank',False) else 1;c.pc=c.r[31];c.next_pc=c.pc+4
  elif c.pc in (0x80058fb4,0x80058af0,0x8005005c):
   c.r[2]=(0x8018d6dc if c.r[4]==0x31 else (0x8018d680 if c.r[5]==0xd2 else 0x8018d6a0))if c.pc==0x80058fb4 else 0;c.pc=c.r[31];c.next_pc=c.pc+4
  else:c.step()
 assert limit and c.r[16:24]==saved and c.r[29]==0x801ff000 and not c.load_hazards
 return c.r[2]
def bytesat(c,addr,size):return bytes(c.get(addr+i,1)for i in range(size))
def start(c):
 before=bytesat(c,RECEIPT,76);assert run(c,'prepare')==1;assert bytesat(c,RECEIPT,76)==before;c.put(RECEIPT,2)
def clearq(c):
 for i in range(32):c.put(0x8014b468+16*i+1,255,1)
 c.put(0x8014b668,0,1)

def suite():
 # Original source may vary/reuse; only our task pointers target the private snapshot.
 for bank in (0x801a0000,0x801c0000,0x801d0000):
  c=fresh(bank=bank);start(c);assert run(c,'step')==0
  assert any(c.get(0x8014b468+16*i+4)==n.RENDER_BASE+0x15b1 for i in range(32))
 c=fresh(0,0);c.put(CONTROL+8+15*4,0xdeadbeef);start(c);assert run(c,'step')==0 and c.get(STATE)==5 and c.get(RECEIPT)==3
 for addr,value,width in [(0x80133c38,0x8019a228,4),(0x80133c44,0x8019ac48,4),(0x8019a218+8,1,1),(0x8019a218+4,4,4),(0x80134020,10,2),(0x80134024,13,2),(n.CAPTURE+8,0,4),(0x8014b380,271,2)]:
  c=fresh();c.put(addr,value,width);before=dict(c.memory);assert run(c,'prepare')==0,(hex(addr),value)
  assert all(v==c.memory[k]for k,v in before.items()if 0x80000000<=k<0x80200000 and not 0x801fef00<=k<0x801ff000)
 # Actual v4 registry shape: bank0 absent is valid; bank3 owns the rows.
 c=fresh();assert c.get(0x8014b2ba,2)==0xffff and c.get(0x8014b2fa,2)==0;start(c)
 for addr,value in [(0x8014b2c0,1),(0x8014b300,197),(0x8014b300,200),(0x8014b298,513),(0x8014b266,198),(0x8014b268,975),(0x8014b266,513),(0x8014b268,2049),(0x8014b29a,367),(0x8014b29a,2049),(0x8014b380,881),(0x8014b340,97)]:
  c=fresh();c.put(addr,value,2);assert run(c,'prepare')==0,(hex(addr),value)
 for offset,count in [(0,17),(782,4)]:
  for i in range(count):
   c=fresh();c.put(PAYLOAD+offset+14*i+12,1,2);assert run(c,'prepare')==0
 # The extra zero rows are installed only during an owned lease, restored exactly.
 c=fresh(3,0);c.put(0x80133fbd,251,1);c.put(CONTROL+84,251)
 for i in range(56):c.put(0x8018e42a+i,(i*11+17)&255,1)
 original_zero=bytesat(c,0x8018e42a,56);registry=bytesat(c,0x8014b260,0x208)
 start(c);assert run(c,'step')==0 and c.get(STATE)==3
 assert bytesat(c,0x8018e42a,56)==bytesat(c,PAYLOAD+782,56)
 clearq(c);c.put(STATE+n.SEEN,1);c.put(0x8014b464,1);assert run(c,'step')==0 and c.get(STATE)==4
 for _ in range(10):assert run(c,'step')==0
 assert c.get(STATE)==7
 assert bytesat(c,0x8018e42a,56)==original_zero
 # Only original status low3 bits are leased; full registry is restored here.
 assert bytesat(c,0x8014b260,0x208)==registry
 # Passive counter selection must match exact original mode bits and zero result.
 for command,flag in [(252,0x23),(253,0x33),(252,0x2b)]:
  c=fresh(flag,100 if flag==0x2b else 12);c.put(0x80133fbd,command,1);c.put(CONTROL+84,command);c.put(CONTROL+88,1);c.put(CONTROL+80,3 if command==252 else 2);start(c);assert c.get(STATE+n.REQUEST+24)==1
 for command,flag in [(252,0x33),(253,0x23),(254,3),(255,3)]:
  c=fresh(flag,12);c.put(0x80133fbd,command,1);c.put(CONTROL+84,command);assert run(c,'prepare')==0
 c=fresh();c.put(0x80133fbd,251,1);c.put(CONTROL+84,251);start(c);assert c.get(STATE+n.REQUEST+24)==1
 for off in (0,2,4,6):
  c=fresh();c.put(0x80133fbd,251,1);c.put(CONTROL+84,251);c.put(0x80134018+off,1,2);assert run(c,'prepare')==0
 c=fresh(0x23,12);c.put(0x80133fbd,252,1);c.put(CONTROL+84,252);c.put(0x80134018,1,2);assert run(c,'prepare')==0
 for off,value in [(92,2),(84,2),(88,2),(80,3)]:
  c=fresh();c.put(CONTROL+off,value);assert run(c,'prepare')==0
 c=fresh();start(c);c.put(0x80133fbc,2,1);assert run(c,'step')==2
 # Ordinary lethal classification follows native HP cap and counter suppression.
 for primary,counter,expected in [((11,100),(3,40),1),((3,12),(11,100),3),((15,100),(7,100),1)]:
  c=fresh(*primary);c.put(0x80134018,counter[0],2);c.put(0x8013401a,counter[1],2);c.put(0x8013401c,counter[1],2)
  start(c);assert c.get(STATE+n.REQUEST+24)==expected
 for primary,counter in [((11,99),(0,0)),((11,100),(11,100)),((0x403,12),(0,0)),((11,100),(3,101))]:
  c=fresh(*primary);c.put(0x80134018,counter[0],2);c.put(0x8013401a,counter[1],2);c.put(0x8013401c,counter[1],2)
  assert run(c,'prepare')==0
 c=fresh();c.invalid_bank=True;assert run(c,'prepare')==0
 c=fresh();start(c);c.invalid_bank=True;assert run(c,'step')==2 and c.get(RECEIPT)==2
 c=fresh();start(c);assert run(c,'step')==0;c.invalid_bank=True;assert run(c,'step')==3 and c.get(RECEIPT)==3
 c=fresh();start(c);c.put(0x80134022,13,2);assert run(c,'step')==2 and c.get(RECEIPT)==2
 c=fresh();start(c);c.put(n.CAPTURE+8,0);assert run(c,'step')==2 and c.get(RECEIPT)==2
 c=fresh();start(c);c.put(0x80153c4c,123);assert run(c,'step')==2 and c.get(RECEIPT)==2
 c=fresh();c.put(0x80133fbd,251,1);c.put(CONTROL+84,251);start(c)
 spans=[(0x8018661c,2560),(0x8014b468,512),(0x8018e42a,56),(0x8018ee02,n.DESC_BYTES),(0x8018d4dc,544),(0x8019e000,544),*n.LEASED]
 before=[bytesat(c,a,z)for a,z in spans]
 # A postlude-only resource byte must be captured at lease, not calc time.
 c.put(0x8019ac28+7,91,1)
 assert run(c,'step')==0 and c.get(STATE)==1 and c.get(RECEIPT)==3
 assert c.get(STATE+4096+32+7,1)==91
 assert c.get(0x8014e978)==0xfffffff4
 clearq(c);c.put(STATE+n.SEEN,2);c.put(0x8014b464,2)
 assert run(c,'step')==0 and c.get(STATE)==2
 assert run(c,'step')==0 and c.get(STATE)==3
 clearq(c);c.put(STATE+n.SEEN,3);c.put(0x8014b464,3)
 assert run(c,'step')==0 and c.get(STATE)==4
 for _ in range(10):assert run(c,'step')==0
 assert c.get(STATE)==7 and c.get(RECEIPT)==3
 assert [bytesat(c,a,z)for a,z in spans]==before
 assert run(c,'step')==1 and c.get(RECEIPT)==4
 c=fresh();start(c);assert run(c,'step')==0;c.put(0x8019ac28,123,1);assert run(c,'step')==3 and c.get(RECEIPT)==3
 # Foreign second stream cannot be hidden behind an admitted first stream.
 c=fresh();start(c);assert run(c,'step')==0
 c.put(0x8018661c,1);c.put(0x8018661c+16,n.RENDER_BASE+0x15b1);c.put(0x8018661c+20,n.RENDER_BASE+0x9000)
 assert run(c,'step')==3 and c.get(RECEIPT)==3
 # Generation/base corruption cannot redirect even authenticated private streams.
 for off,value in [(n.BANK_BASE_OFFSET,0x801c0000),(n.BANK_BASE_OFFSET,n.RENDER_BASE+4),(n.RENDER_EPOCH_OFFSET,3)]:
  c=fresh();c.put(n.CAPTURE+off,value);assert run(c,'prepare')==0
  c=fresh();start(c);c.put(n.CAPTURE+off,value);assert run(c,'step')==2
  c=fresh();start(c);assert run(c,'step')==0;c.put(n.CAPTURE+off,value);assert run(c,'step')==3
 for relative in (0x133a,0x136f,0x15b1,0x15d2,0x1627,0x1632,0x163d,0x1648):
  c=fresh();start(c);assert run(c,'step')==0;clearq(c)
  c.put(0x8018661c,1);c.put(0x8018661c+16,n.RENDER_BASE+relative);c.put(0x8018661c+20,0)
  assert run(c,'step')==0 and c.get(RECEIPT)==3
 c=fresh();start(c);assert run(c,'step')==0;c.put(0x8018661c,1);c.put(0x8018661c+16,0x801c15b1);c.put(0x8018661c+20,0);assert run(c,'step')==3
 # Window repair replays the two overwritten original instructions and only
 # touches the exact four admitted 40x28 packet grids after lease restoration.
 c=fresh();c.put(STATE,7);c.put(STATE+28,15)
 buffers=[0x80182f1c,0x8017e91c,0x8018ce1c,0x8018881c]
 for idx,buf in enumerate(buffers):c.put(0x8011a438+idx*4,buf)
 for window in range(2):
  for bank in range(2):
   idx=window*2+bank;buf=buffers[idx]
   for j in range(40*28*16):c.put(buf+j,(j*7+5)%251,1)
   old=bytesat(c,buf,40*28*16)
   c.put(0x80133f70,bank);c.r[18]=buf;c.r[21]=0;c.r[22]=window;c.r[30]=21
   c.r[29]=0x801ff000;c.r[31]=END;saved=c.r[:]
   c.pc=x['entries']['window_template'];c.next_pc=c.pc+4;c.pending_load=None
   for _ in range(100000):
    if c.pc==END:break
    c.step()
   else:raise AssertionError('Window hook did not return')
   assert c.r[19]==0 and c.r[2]==84 and c.r[29]==saved[29]
   assert all(c.r[r]==saved[r]for r in range(1,32)if r not in(2,19))
   new=bytesat(c,buf,40*28*16)
   for row in range(28):
    for col in range(40):
     q=(row*40+col)*16;expect=bytearray(old[q:q+16]);expect[3]=3;expect[7]=0x75
     expect[8:10]=(col*8).to_bytes(2,'little');expect[10:12]=(row*8).to_bytes(2,'little')
     assert new[q:q+16]==expect
 assert c.get(STATE+28)==0 and not c.load_hazards
 return {'synthetic_emitted_mips' :'PASS','admission_rejections':58,'all_21_descriptor_chains_rejected_if_nonzero':True,'zero_rows_restored':True,'empty_counter_fb_cases':1,'ordinary_lethal_cases':3,'guard_dodge_cases':3,'full_queue_pool_metadata_globals_restored':True,'postlude_raw_snapshot':True,'game_execution':False,'window_buffers_verified':4,'foreign_secondary_stream_rejected':True,'code_bytes':len(x['code'])}
if __name__=='__main__':print(json.dumps(suite(),indent=2))
