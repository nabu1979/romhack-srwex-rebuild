# SPDX-License-Identifier: MIT
"""EX-only uninstalled control candidate. Native input issuer is separate; no gameplay admission or result display.

Receipt ABI is NOT authorization by itself: integration must supply the separately tested native prompt issuer,
ordinary-result/recipient admission,
root/prompt cancellation and initialized private state before installation.
This emitter never writes game flags, unit data, VM PC or commit handlers.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'music-cache'))
from assembler import Assembler,need
BOOT_SHA256='9cdc5cd2a63540d62a8f9c2edaa837eea6e06fb30580777a989f393f1e106f7b'
OPERAND=0x80133E88; DEPTH=0x80133EA8; PREFIX=0x80148C18
CALC=0x8008D6DC; CALC_OPERAND=0x80011E66; D0_OPERAND=0x80011E68
D0_TRUE=0x800B35C8; D0_FALSE=0x800B35D8
MAX_DEPTH=15; STATE_BYTES=80; GENERATION=72; ADMISSION=76
# phase0 idle,3 pending,1 calculated; depth4,prefix[16]8..71,
# request generation72 nonzero, independent admission76 exactly1.
ALLOWED_FLAGS=(0,1,2,3,6,7,10,11,14,15)

def emit(base,state):
 need(base%4==state%4==0,'aligned bindings')
 need(0x80200000<=base<0x807FE000 and 0x80200000<=state<=0x807FFFFF-STATE_BYTES,'expanded RAM bindings')
 a=Assembler(base)
 def ld(r,o,b):a.lw(r,o,b);a.nop()
 def eq(x,y,l):a.b(4,x,y,l);a.nop()
 def ne(x,y,l):a.b(5,x,y,l);a.nop()
 def ck(r,n,l):a.li('t7',n);ne(r,'t7',l)
 def read(r,p):a.li('t6',p);ld(r,0,'t6')
 def owner(tag,operand,bad):
  read('t1',OPERAND);ck('t1',operand,bad)
  ld('t1',4,'t0');a.i(11,'t2','t1',1,'sltiu');ne('t2','zero',bad)
  a.i(11,'t2','t1',MAX_DEPTH+1,'sltiu');eq('t2','zero',bad)
  read('t2',DEPTH);ne('t1','t2',bad)
  a.li('t2',PREFIX);a.add('t3','t0',8)
  a.label(tag+'_loop');ld('t4',0,'t2');ld('t5',0,'t3');ne('t4','t5',bad)
  a.add('t2','t2',4);a.add('t3','t3',4);a.add('t1','t1',-1);ne('t1','zero',tag+'_loop')
 # Entry via89/04 subtable. Original calculation always runs exactly once.
 a.label('calculation');a.add('sp','sp',-104)
 for i,r in enumerate(['s0','s1','ra']):a.sw(r,16+4*i,'sp')
 a.li('s0',state);ld('s1',GENERATION,'s0')
 for i,r in enumerate(['t0','t1','t2','t3','t4','t5','t6','t7']):a.sw(r,32+4*i,'sp')
 a.mov('t0','s0');ld('t1',0,'t0');ck('t1',3,'pre_invalid')
 owner('pre_owner',CALC_OPERAND,'pre_invalid');a.j('pre_done');a.nop()
 a.label('pre_invalid');a.li('s1',0)
 a.label('pre_done')
 for i,r in enumerate(['t0','t1','t2','t3','t4','t5','t6','t7']):ld(r,32+4*i,'sp')
 a.j(CALC,True);a.nop()
 preserved=['v0','v1','a0','a1','a2','a3','t0','t1','t2','t3','t4','t5','t6','t7']
 for i,r in enumerate(preserved):a.sw(r,32+4*i,'sp')
 a.mov('t0','s0');ld('t1',0,'t0');ck('t1',3,'calc_done')
 eq('s1','zero','calc_cancel');ld('t1',GENERATION,'t0');ne('t1','s1','calc_cancel')
 ck('v0',0x6001,'calc_cancel');ld('t1',ADMISSION,'t0');ck('t1',1,'calc_cancel')
 owner('calc_owner',CALC_OPERAND,'calc_cancel')
 a.li('t1',1);a.sw('t1',0,'t0');a.j('calc_done');a.nop()
 a.label('calc_cancel');a.sw('zero',0,'t0')
 a.label('calc_done')
 for i,r in enumerate(preserved):ld(r,32+4*i,'sp')
 for i,r in enumerate(['s0','s1','ra']):ld(r,16+4*i,'sp')
 a.add('sp','sp',104);a.jr('ra');a.nop()
 # Entry replaces beq+nop at800B35C0 only, AFTER original test helper.
 a.label('d0_gate');a.add('sp','sp',-40)
 regs=['t0','t1','t2','t3','t4','t5','t6','t7']
 for i,r in enumerate(regs):a.sw(r,4*i,'sp')
 a.li('t0',state);ld('t1',0,'t0');ck('t1',1,'original')
 ld('t1',GENERATION,'t0');eq('t1','zero','cancel');ld('t1',ADMISSION,'t0');ck('t1',1,'cancel')
 owner('gate_owner',D0_OPERAND,'cancel')
 # Reject unclassified flagwords rather than guessing special-ability names.
 for side,addr in enumerate([0x80134018,0x80134020]):
  a.li('t6',addr);a.mem(37,'t1',0,'t6');a.nop()
  for v in ALLOWED_FLAGS:a.li('t7',v);eq('t1','t7',f'flags{side}_ok')
  a.j('cancel');a.nop();a.label(f'flags{side}_ok')
 # Consume receipt exactly once. Original transient condition-helper chosen;
 # original F0, shared conditional postlude and originalcommit still run.
 a.sw('zero',0,'t0');a.sw('zero',ADMISSION,'t0');a.j('true');a.nop()
 a.label('cancel');a.sw('zero',0,'t0');a.sw('zero',ADMISSION,'t0')
 a.label('original');eq('v0','zero','false')
 for name,target in [('true',D0_TRUE),('false',D0_FALSE)]:
  a.label(name)
  for i,r in enumerate(regs):ld(r,4*i,'sp')
  a.add('sp','sp',40);a.j(target);a.nop()
 blob=a.finish();need(not(base<state+STATE_BYTES and state<base+len(blob)),'code/state disjoint')
 return blob,a.rows,a.labels
