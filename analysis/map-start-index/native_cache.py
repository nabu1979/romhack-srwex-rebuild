# SPDX-License-Identifier: MIT
"""EX-only optional metadata index reuse. No asset reader/media patch writer.
Four original seams; caller must also invalidate on EVERY existing root reset.
No payload/decoder/GPU substitution. Original index table remains untouched.
"""
from pathlib import Path
import importlib.util
from contract import START,END,PAIRS,FILE_LENGTH,LBA
p=Path(__file__).resolve().parents[1]/'music-cache/assembler.py'
s=importlib.util.spec_from_file_location('ex_index_assembler',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
BASE=0x8020E000;STATE=0x8021E000;PAIRS_BASE=0x8021E100
ACT=0;GEN=4;VALID=8;DEPTH=12;PREFIX_COPY=16;TABLE=80;STATE_BYTES=96
VM=0x80133E88;VM_DEPTH=0x80133EA8;VM_PREFIX=0x80148C18
DIR_ORIGIN=0x80148CE6;DIR_LENGTH=0x80148D68;INDEX_SLOT=0x80116DF4
ORIGIN=0x00501847 # Original EX BCD MSF 47:18:50 (LBA212750 +150)
PREIMAGES={0x800520A0:0x8C700000,0x800520A4:0x2402FFFF,
 0x800522E8:0x8C680000,0x800522EC:0x2402FFFF,
 0x80051C60:0x1053FFB5,0x80051C64:0x02921004,
 0x80062E30:0x90430000,0x80062E34:0x24420001}

def emit(base=BASE,state=STATE,pairs=PAIRS_BASE):
 if (base,state,pairs)!=(BASE,STATE,PAIRS_BASE):raise ValueError('Parent-approved EX reservation required')
 a=m.Assembler(base);regs=['v0','v1','a0','a1','a2','a3','t0','t1','t2','t3','t4','t5','t6','t7','t8','t9','ra']
 def ld(r,o=0,b='t0',w=4):a.i({1:36,2:37,4:35}[w],r,b,o,'load');a.nop()
 def st(r,o=0,b='t0'):a.sw(r,o,b)
 def eq(x,y,l):a.b(4,x,y,l);a.nop()
 def ne(x,y,l):a.b(5,x,y,l);a.nop()
 def j(l):a.j(l);a.nop()
 def ck(r,n,l):a.li('t7',n);ne(r,'t7',l)
 def read(r,addr,w=4):a.li('t6',addr);ld(r,0,'t6',w)
 def save():
  a.add('sp','sp',-80)
  for i,r in enumerate(regs):st(r,i*4,'sp')
 def restore():
  for i,r in enumerate(regs):ld(r,i*4,'sp')
  a.add('sp','sp',80)
 def invalidate():a.li('t0',state);st('zero',ACT);st('zero',VALID)
 def identity(bad):
  read('t1',DIR_ORIGIN,2);ck('t1',ORIGIN&65535,bad)
  read('t1',DIR_ORIGIN+2,2);ck('t1',ORIGIN>>16,bad)
  read('t1',DIR_LENGTH);ck('t1',FILE_LENGTH,bad)
  read('t1',INDEX_SLOT);ck('t1',0xffffffff,bad)
 def context(tag,bad):
  a.li('t0',state);ld('t1',ACT);ck('t1',1,bad);ld('t1',GEN);eq('t1','zero',bad)
  ld('t1',DEPTH);a.i(11,'t2','t1',16,'sltiu');eq('t2','zero',bad)
  read('t2',VM_DEPTH);ne('t1','t2',bad)
  read('t2',0x800105F8);ck('t2',0x800105FC,bad);ld('t3',TABLE);ne('t2','t3',bad)
  eq('t1','zero',tag+'_done');a.li('t2',VM_PREFIX);a.li('t3',state+PREFIX_COPY)
  a.label(tag+'_loop');ld('t4',0,'t2');ld('t5',0,'t3');ne('t4','t5',bad)
  a.add('t2','t2',4);a.add('t3','t3',4);a.add('t1','t1',-1);ne('t1','zero',tag+'_loop');a.label(tag+'_done')
 a.label('cold_init');a.li('t0',state)
 for off in range(0,STATE_BYTES,4):st('zero',off)
 a.li('t0',pairs)
 for off in range(0,24,4):st('zero',off)
 a.jr('ra');a.nop()
 # Leaf contract: t0 clobbered only; caller's root adapter may inline these stores.
 a.label('invalidate');invalidate();a.jr('ra');a.nop()
 a.label('vm_fetch');save();a.li('t0',state)
 ck('v0',START,'not_start');st('zero',ACT);st('zero',VALID)
 ld('t1',GEN);a.li('t2',0xffffffff);eq('t1','t2','scope_out');a.add('t1','t1',1);st('t1',GEN)
 read('t1',0x800105F8);ck('t1',0x800105FC,'scope_out');st('t1',TABLE)
 read('t1',VM_DEPTH);a.i(11,'t2','t1',16,'sltiu');eq('t2','zero','scope_out');st('t1',DEPTH)
 eq('t1','zero','scope_publish');a.li('t2',VM_PREFIX);a.li('t3',state+PREFIX_COPY)
 a.label('scope_copy');ld('t4',0,'t2');a.li('t5',0x80010000);a.rr(43,'t5','t4','t5','sltu');ne('t5','zero','scope_out');a.li('t5',0x80200000);a.rr(43,'t5','t4','t5','sltu');eq('t5','zero','scope_out');st('t4',0,'t3')
 a.add('t2','t2',4);a.add('t3','t3',4);a.add('t1','t1',-1);ne('t1','zero','scope_copy')
 a.label('scope_publish');a.li('t1',1);st('t1',ACT);j('scope_out')
 a.label('not_start');ck('v0',END,'scope_out');st('zero',ACT);st('zero',VALID)
 a.label('scope_out');restore();a.emit(0x90430000,'original lbu v1,0(v0)');a.j(0x80062E38);a.emit(0x24420001,'original addiu v0,v0,1')
 # Read the real original slot first. Only owned24B replaces local pointer.
 for name,reg,mode,index,pc,resume in [('async','s0','s1','s4',0x800520A0,0x800520A8),('sync','t0','a0','a2',0x800522E8,0x800522F0)]:
  a.label(name);a.emit(PREIMAGES[pc],'original index pointer load');a.nop();save()
  a.mov('t8',reg);a.mov('t6',mode);a.mov('t7',index)
  a.j('lookup',True);a.nop()
  if reg=='t0':st('t8',regs.index('t0')*4,'sp')
  else:a.mov(reg,'t8')
  restore();a.j(resume);a.li('v0',-1)
 a.label('lookup');a.li('t5',17);ne('t6','t5','lookup_out');a.add('t5','t7',-179);a.i(11,'t4','t5',3,'sltiu');eq('t4','zero','lookup_out');a.li('t4',0xffffffff);ne('t8','t4','lookup_out')
 # Exact three issuing VM operands, not arbitrary same-index consumers.
 a.shift(0,'t4','t5',3,'sll');a.shift(0,'t5','t5',2,'sll');a.rr(33,'t4','t4','t5','addu');a.li('t5',0x80010BDF);a.rr(33,'t4','t4','t5','addu');read('t5',VM);ne('t4','t5','lookup_bad')
 context('lookup_context','lookup_bad');ld('t1',VALID);ck('t1',1,'lookup_out');identity('lookup_bad')
 for i,v in enumerate(sum((list(p) for p in PAIRS),[])):read('t1',pairs+4*i);ck('t1',v,'lookup_bad')
 a.li('t8',pairs-179*8);j('lookup_out')
 a.label('lookup_bad');invalidate()
 a.label('lookup_out');a.jr('ra');a.nop()
 a.label('header');save();ck('s5',17,'header_out');ck('s2',189,'header_out')
 context('fill_context','header_bad');ne('v0','zero','header_bad')
 for r,n in [('s3',0xffffffff),('s4',3),('s6',3),('s7',0x801C0000)]:ck(r,n,'header_bad')
 read('t1',VM);ck('t1',0x80010BDC,'header_bad');identity('header_bad')
 for i,v in enumerate(sum((list(p) for p in PAIRS),[])):read('t1',0x801C0598+4*i);ck('t1',v,'header_bad')
 # Copy exact immutablepairs only after allchecks, then publish in ownedstate.
 for i in range(6):read('t1',0x801C0598+4*i);a.li('t0',pairs);st('t1',4*i)
 a.li('t0',state);a.li('t1',1);st('t1',VALID);j('header_out')
 a.label('header_bad');invalidate()
 a.label('header_out');restore();a.b(4,'v0','s3','header_failure');a.emit(0x02921004,'original sllv v0,s2,s4')
 a.j(0x80051C68);a.nop();a.label('header_failure');a.j(0x80051B38);a.nop()
 code=a.finish();assert len(code)<=8192
 patches=[]
 for pc,label in [(0x800520A0,'async'),(0x800522E8,'sync'),(0x80051C60,'header'),(0x80062E30,'vm_fetch')]:
  patches.extend([(pc,PREIMAGES[pc],0x08000000|((a.labels[label]>>2)&0x3ffffff)),(pc+4,PREIMAGES[pc+4],0)])
 return {'code':code,'entries':a.labels,'patches':patches,'state':state,'pairs':pairs,'root_clear_offsets':[ACT,VALID],'generation_offset':GEN,'integrated':False}
