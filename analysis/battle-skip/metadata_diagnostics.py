# SPDX-License-Identifier: MIT
"""Optional CPU metadata observation only; no pixel capture or gameplay writes."""
from pathlib import Path
import importlib.util
p=Path(__file__).resolve().parents[1]/'music-cache/assembler.py'
s=importlib.util.spec_from_file_location('ex_metadata_diag_asm',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
BASE=0x8020E000;STATE=0x80220000;SLOT_BYTES=0x6000
SLOTS=tuple(STATE+0x100+i*SLOT_BYTES for i in range(5))
STATE_BYTES=0x100+5*SLOT_BYTES;MAGIC=0x444D5845;FROZEN_MAGIC=0x464D5845
REGISTRY=0x100;REGISTRY_BYTES=0x208;DESCRIPTORS=0x400;PALETTES=0x3C00

def event(a,phase,enabled):
 if not enabled:return
 a.add('sp','sp',-16);a.i(43,'t9','sp',0,'sw');a.i(43,'ra','sp',4,'sw')
 a.li('t9',phase);a.j(BASE,True);a.nop()
 a.i(35,'t9','sp',0,'lw');a.nop();a.i(35,'ra','sp',4,'lw');a.nop();a.add('sp','sp',16)

def emit():
 a=m.Assembler(BASE)
 def ld(r,o=0,b='t0',op=35):a.i(op,r,b,o,'load');a.nop()
 def st(r,o=0,b='t4'):a.i(43,r,b,o,'sw')
 def br(op,x,y,l):a.b(op,x,y,l);a.nop()
 def jump(l):a.j(l);a.nop()
 def call(l):a.j(l,True);a.nop()
 regs=['t0','t1','t2','t3','t4','t5','t6','t7','t8','ra']
 a.label('event');a.add('sp','sp',-48)
 for i,r in enumerate(regs):st(r,4*i,'sp')
 a.li('t0',STATE);ld('t1');br(5,'t1','zero','out')
 a.li('t1',3);br(4,'t9','t1','freeze')
 a.li('t0',0x8021F010);ld('t1');br(5,'t1','zero','out')
 a.li('t4',SLOTS[0]);a.li('t1',1);br(4,'t9','t1','pre')
 a.li('t1',2);br(5,'t9','t1','out');a.li('t4',SLOTS[1]);jump('snapshot')
 a.label('pre');a.li('t0',STATE);ld('t1',8);a.add('t1','t1',1);st('t1',8,'t0');jump('snapshot')
 a.label('freeze')
 for src,dst in zip(SLOTS[:2],SLOTS[2:4]):
  a.li('t0',src);a.li('t1',dst);a.li('t2',SLOT_BYTES);call('copy')
 a.li('t4',SLOTS[4])
 a.label('snapshot')
 # Unpublish before filling. Readers use copied lengths and invalid bits.
 for off in range(0,64,4):st('zero',off)
 a.li('t0',1);st('t0',4);st('t9',8);a.li('t0',STATE);ld('t1',8);st('t1',60)
 for off,addr in [(12,0x80219000),(16,0x80133E88),(20,0x80219024),(44,0x80219004),(48,0x80219008)]:
  a.li('t0',addr);ld('t1');st('t1',off)
 a.li('t0',0x8014B260);a.add('t1','t4',REGISTRY);a.li('t2',REGISTRY_BYTES);call('copy')
 # Read the copied registry, so capacity/pointer and table source agree.
 for label,ptroff,capoff,maxcap,stride,dstoff,hdroff,bytesoff,err in [
  ('descriptor',28,6,1024,14,DESCRIPTORS,24,52,1),
  ('palette',32,8,4096,2,PALETTES,32,56,2)]:
  ld('t5',REGISTRY+ptroff,'t4');ld('t6',REGISTRY+capoff,'t4',37)
  st('t5',hdroff);st('t6',hdroff+4)
  a.li('t0',maxcap);a.rr(43,'t1','t0','t6','sltu');br(5,'t1','zero',label+'_bad')
  a.i(12,'t1','t5',1,'andi');br(5,'t1','zero',label+'_bad')
  a.li('t0',0x80000000);a.rr(43,'t1','t5','t0','sltu');br(5,'t1','zero',label+'_bad')
  if stride==14:
   a.shift(0,'t7','t6',4,'sll');a.shift(0,'t0','t6',1,'sll');a.rr(35,'t7','t7','t0','subu')
  else:a.shift(0,'t7','t6',1,'sll')
  a.li('t0',0x80200000);a.rr(35,'t0','t0','t7','subu');a.rr(43,'t1','t0','t5','sltu');br(5,'t1','zero',label+'_bad')
  a.mov('t0','t5');a.add('t1','t4',dstoff);a.mov('t2','t7');call('copy');st('t7',bytesoff);jump(label+'_done')
  a.label(label+'_bad');ld('t0',40,'t4');a.i(13,'t0','t0',err,'ori');st('t0',40)
  a.label(label+'_done')
 a.li('t0',MAGIC);st('t0',0)
 a.li('t0',3);br(5,'t9','t0','out')
 a.li('t4',STATE);a.li('t0',1);st('t0',4);a.li('t0',FROZEN_MAGIC);st('t0',0)
 a.label('out')
 for i,r in enumerate(regs):ld(r,4*i,'sp')
 a.add('sp','sp',48);a.jr('ra');a.nop()
 a.label('copy');br(4,'t2','zero','copy_done')
 a.label('copy_loop');ld('t3',0,'t0',36);a.i(40,'t3','t1',0,'sb');a.add('t0','t0',1);a.add('t1','t1',1);a.add('t2','t2',-1);br(5,'t2','zero','copy_loop')
 a.label('copy_done');a.jr('ra');a.nop()
 code=a.finish()
 if len(code)>0x2000:raise ValueError('Metadata diagnostic code reservation')
 return {'code':code,'entries':a.labels,'state':STATE,'state_bytes':STATE_BYTES,'bytes':len(code)}
