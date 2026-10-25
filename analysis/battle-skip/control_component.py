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
MAX_DEPTH=15; STATE_BYTES=96; GENERATION=72; ADMISSION=76
# phase0 idle,3 pending,1 calculated; depth4,prefix[16]8..71,
# request generation72 nonzero, independent admission76 exactly1.
ALLOWED_FLAGS=(0,1,2,3,6,7,10,11,14,15)

from diagnostics import event as diagnostic_event

def emit(base,state,*,receipt,prepare,diagnostics=False):
 need(base%4==state%4==receipt%4==prepare%4==0,'aligned bindings')
 need(0x80200000<=receipt<=0x807FFF00 and 0x80200000<=prepare<0x80800000,'explicit high RAM display API')
 need(0x80200000<=base<0x807FE000 and 0x80200000<=state<=0x807FFFFF-STATE_BYTES,'expanded RAM bindings')
 a=Assembler(base)
 def diag(code):diagnostic_event(a,code,diagnostics)
 def ld(r,o,b):a.lw(r,o,b);a.nop()
 def eq(x,y,l):a.b(4,x,y,l);a.nop()
 def ne(x,y,l):a.b(5,x,y,l);a.nop()
 def ck(r,n,l):a.li('t7',n);ne(r,'t7',l)
 def read(r,p):a.li('t6',p);ld(r,0,'t6')
 def commands(bad):
  # Original EX primary/counter bytes must match the authenticated input choice.
  for off,addr in [(92,0x80133FBC),(84,0x80133FBD)]:
   a.li('t6',addr);a.mem(36,'t1',0,'t6');a.nop();ld('t2',off,'t0');ne('t1','t2',bad)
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
 diag(0x21);a.mov('t0','s0');ld('t1',0,'t0');ck('t1',3,'pre_invalid')
 owner('pre_owner',CALC_OPERAND,'pre_invalid');a.j('pre_done');a.nop()
 a.label('pre_invalid');diag(0xFFFF);a.li('s1',0)
 a.label('pre_done')
 for i,r in enumerate(['t0','t1','t2','t3','t4','t5','t6','t7']):ld(r,32+4*i,'sp')
 a.j(CALC,True);a.nop()
 preserved=['v0','v1','a0','a1','a2','a3','t0','t1','t2','t3','t4','t5','t6','t7','t8','t9']
 for i,r in enumerate(preserved):a.sw(r,32+4*i,'sp')
 a.mov('t0','s0');ld('t1',0,'t0');ck('t1',3,'calc_done')
 eq('s1','zero','calc_cancel');ld('t1',GENERATION,'t0');ne('t1','s1','calc_cancel')
 diag(0x22);ck('v0',0x6001,'calc_cancel')
 diag(0x23);owner('calc_owner',CALC_OPERAND,'calc_cancel');diag(0x24);commands('calc_cancel')
 # Do not replace a selected/leased/restored/faulted display generation.
 diag(0x25);a.li('t6',receipt);ld('t1',0,'t6');eq('t1','zero','prepare_header')
 a.li('t7',1);eq('t1','t7','prepare_header');ck('t1',5,'calc_cancel')
 a.label('prepare_header');a.sw('zero',0,'t6');a.sw('s1',4,'t6')
 ld('t1',4,'t0');a.sw('t1',8,'t6');a.add('t2','t0',8);a.add('t3','t6',12)
 a.label('receipt_copy');ld('t4',0,'t2');a.sw('t4',0,'t3');a.add('t2','t2',4);a.add('t3','t3',4);a.add('t1','t1',-1);ne('t1','zero','receipt_copy')
 a.li('t1',1);a.sw('t1',0,'t6');a.mov('a0','s0');a.li('a1',receipt)
 a.j(prepare,True);a.nop();ck('v0',1,'prepare_reject')
 a.mov('t0','s0');owner('post_prepare_owner',CALC_OPERAND,'prepare_reject')
 ld('t1',GENERATION,'t0');ne('t1','s1','prepare_reject')
 a.li('t6',receipt);ld('t1',0,'t6');ck('t1',1,'prepare_reject');ld('t1',4,'t6');ne('t1','s1','prepare_reject')
 a.li('t1',1);a.sw('t1',ADMISSION,'t0');a.sw('t1',0,'t0');a.j('calc_done');a.nop()
 a.label('prepare_reject');a.li('t6',receipt);ld('t1',0,'t6');a.li('t7',1);ne('t1','t7','calc_cancel')
 a.sw('zero',0,'t6')
 a.label('calc_cancel');diag(0xFFFF);a.mov('t0','s0');a.sw('zero',0,'t0');a.sw('zero',ADMISSION,'t0')
 a.label('calc_done')
 for i,r in enumerate(preserved):ld(r,32+4*i,'sp')
 for i,r in enumerate(['s0','s1','ra']):ld(r,16+4*i,'sp')
 a.add('sp','sp',104);a.jr('ra');a.nop()
 # Entry replaces beq+nop at800B35C0 only, AFTER original test helper.
 a.label('d0_gate');a.add('sp','sp',-40)
 regs=['t0','t1','t2','t3','t4','t5','t6','t7']
 for i,r in enumerate(regs):a.sw(r,4*i,'sp')
 diag(0x41);a.li('t0',state);ld('t1',0,'t0');ck('t1',1,'original')
 ld('t1',GENERATION,'t0');eq('t1','zero','cancel');ld('t1',ADMISSION,'t0');ck('t1',1,'cancel')
 diag(0x42);owner('gate_owner',D0_OPERAND,'cancel')
 a.li('t6',receipt);ld('t1',0,'t6');ck('t1',1,'cancel')
 ld('t1',4,'t6');ld('t2',GENERATION,'t0');ne('t1','t2','cancel')
 ld('t1',8,'t6');ld('t2',4,'t0');ne('t1','t2','cancel')
 a.add('t2','t6',12);a.add('t3','t0',8)
 a.label('receipt_match');ld('t4',0,'t2');ld('t5',0,'t3');ne('t4','t5','cancel');a.add('t2','t2',4);a.add('t3','t3',4);a.add('t1','t1',-1);ne('t1','zero','receipt_match')
 diag(0x43);commands('cancel')
 # Primary must be ordinary. Counter may be original defend FD / evade FC.
 a.li('t6',0x80133FBC);a.mem(36,'t1',0,'t6');a.nop();a.i(11,'t2','t1',0xFB,'sltiu');eq('t2','zero','cancel')
 a.li('t6',0x80133FBD);a.mem(36,'t4',0,'t6');a.nop()
 a.i(11,'t2','t4',0xFB,'sltiu');ne('t2','zero','command_ok')
 a.li('t7',0xFB);ne('t4','t7','not_empty_counter')
 for off in (0,4):
  a.li('t6',0x80134018);ld('t1',off,'t6');ne('t1','zero','cancel')
 a.j('command_ok');a.nop();a.label('not_empty_counter')
 a.li('t7',0xFC);eq('t4','t7','nonattack_command');ck('t4',0xFD,'cancel')
 a.label('nonattack_command')
 for off in (0,2,4):
  a.li('t6',0x80134018);a.mem(37,'t1',off,'t6');a.nop();ne('t1','zero','cancel')
 a.label('command_ok')
 # Reject unclassified flagwords; normalize only the source-proven original command mode.
 diag(0x44)
 for side,addr in enumerate([0x80134018,0x80134020]):
  a.li('t6',addr);a.mem(37,'t1',0,'t6');a.nop()
  if addr==0x80134020:
   a.li('t7',0xFC);ne('t4','t7','not_evade');a.i(14,'t1','t1',0x20,'xori');a.j('mode_done');a.nop()
   a.label('not_evade');a.li('t7',0xFD);ne('t4','t7','mode_done');a.i(14,'t1','t1',0x30,'xori');a.label('mode_done')
  for v in ALLOWED_FLAGS:a.li('t7',v);eq('t1','t7',f'flags{side}_ok')
  a.j('cancel');a.nop();a.label(f'flags{side}_ok')
 # Consume receipt exactly once. Original transient condition-helper chosen;
 # original F0, shared conditional postlude and originalcommit still run.
 diag(0x45);a.li('t6',receipt);a.li('t1',2);a.sw('t1',0,'t6');a.sw('zero',0,'t0');a.sw('zero',ADMISSION,'t0');a.j('true');a.nop()
 a.label('cancel');diag(0xFFFF);a.sw('zero',0,'t0');a.sw('zero',ADMISSION,'t0')
 a.label('original');eq('v0','zero','false')
 for name,target in [('true',D0_TRUE),('false',D0_FALSE)]:
  a.label(name)
  for i,r in enumerate(regs):ld(r,4*i,'sp')
  a.add('sp','sp',40);a.j(target);a.nop()
 blob=a.finish();need(not(base<state+STATE_BYTES and state<base+len(blob)),'code/state disjoint')
 need(base+len(blob)<=0x80800000,'code extent')
 need(not(state<receipt+256 and receipt<state+STATE_BYTES),'separate receipt')
 return blob,a.rows,a.labels
