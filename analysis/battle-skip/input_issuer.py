# SPDX-License-Identifier: MIT
"""EX native mapped-input issuer, uninstalled; never grants admission itself.
Exact prompt/caller/menu + release/press ownership, original hook replay.
All caller ancestry is captured, depth1..15 bounded. Control ABI96 stores
logical remap80, expected counter84, role88, primary92 as u32. Known terminal return
qualifies the battle subtree; runtime scenarios still require user validation.
"""
from control_component import Assembler,need,OPERAND,DEPTH,PREFIX,MAX_DEPTH,STATE_BYTES,GENERATION,ADMISSION
CURRENT=0x8014D704;REPEAT=0x8014D702
MENU=0x8013403C;SELECTION=0x8014E078;REMAP=0x8014A570
PLAYER_OPERAND=0x80011DE1;ENEMY_OPERAND=0x80011D6C
PLAYER_RETURNS=(0x8001138B,0x800112A3);ENEMY_RETURN=0x8001743F
CHOICE=80;EXPECTED_COUNTER=84;ROLE=88;PRIMARY=92
COMMAND_PRIMARY=0x80133FBC;COMMAND_COUNTER=0x80133FBD

from diagnostics import event as diagnostic_event

def emit(base,state,*,receipt=None,diagnostics=False):
 need(base%4==state%4==0,'aligned')
 need(STATE_BYTES>=96,'control state must provide frozen 96-byte issuer ABI')
 need(0x80200000<=base<0x807FE000 and 0x80200000<=state<=0x807FFFFF-STATE_BYTES,'expanded RAM')
 a=Assembler(base);regs=['t0','t1','t2','t3','t4','t5','t6','t7'];frame=48
 def diag(code):diagnostic_event(a,code,diagnostics)
 def ld(r,o,b,width=4):a.mem({1:36,2:37,4:35}[width],r,o,b);a.nop()
 def read(r,p,width=4):a.li('t6',p);ld(r,0,'t6',width)
 def ne(x,y,l):a.b(5,x,y,l);a.nop()
 def eq(x,y,l):a.b(4,x,y,l);a.nop()
 def ck(r,n,l):a.li('t7',n);ne(r,'t7',l)
 for role in ['player','enemy']:
  a.label(role);a.add('sp','sp',-frame)
  for i,r in enumerate(regs):a.sw(r,4*i,'sp')
  a.li('t0',0 if role=='player'else 1);a.sw('t0',32,'sp');a.j('inspect');a.nop()
 a.label('inspect');a.li('t0',state)
 if diagnostics:
  ld('t1',0,'t0');a.li('t7',3);ne('t1','t7','diagnostic_no_pending_cancel')
  diag(0x13);diag(0xFFFF);a.label('diagnostic_no_pending_cancel')
 # Every new original prompt sampling invalidates an old pending/calculated
 # request. Only phase7 (release armed) may survive to accept the first press.
 ld('t1',0,'t0');a.li('t7',7);eq('t1','t7','route')
 a.sw('zero',0,'t0');a.sw('zero',ADMISSION,'t0')
 a.label('route');read('t1',DEPTH)
 a.i(11,'t2','t1',1,'sltiu');ne('t2','zero','cancel')
 a.i(11,'t2','t1',MAX_DEPTH+1,'sltiu');eq('t2','zero','cancel')
 # Last return in current full prefix must identify a proven battle caller.
 a.add('t2','t1',-1);a.shift(0,'t2','t2',2,'sll');a.li('t3',PREFIX);a.rr(33,'t3','t3','t2','addu');ld('t4',0,'t3')
 ld('t2',32,'sp');ne('t2','zero','enemy_route')
 read('t2',OPERAND);ck('t2',PLAYER_OPERAND,'cancel')
 a.li('t7',PLAYER_RETURNS[0]);eq('t4','t7','player_caller');ck('t4',PLAYER_RETURNS[1],'cancel')
 a.label('player_caller');ne('a1','zero','cancel');read('t2',CURRENT,2);ne('a0','t2','cancel')
 a.li('t5',10);a.j('menu');a.nop()
 a.label('enemy_route');read('t2',OPERAND);ck('t2',ENEMY_OPERAND,'cancel');ck('t4',ENEMY_RETURN,'cancel')
 ne('v0','zero','cancel');read('t2',REPEAT,2);ne('s3','t2','cancel');a.li('t5',11)
 a.label('menu');read('t2',MENU,1);ne('t2','t5','cancel')
 a.li('t3',SELECTION);a.rr(33,'t3','t3','t5','addu');ld('t2',0,'t3',1)
 ld('t4',32,'sp');ne('t4','zero','enemy_choice')
 ne('t2','zero','cancel');a.j('choice_lookup');a.nop()
 a.label('enemy_choice');a.i(11,'t4','t2',4,'sltiu');eq('t4','zero','cancel')
 a.label('choice_lookup');a.li('t3',REMAP);a.rr(33,'t3','t3','t2','addu');ld('t2',0,'t3',1)
 ld('t4',32,'sp');ne('t4','zero','enemy_remap');ne('t2','zero','cancel');a.j('choice_ready');a.nop()
 a.label('enemy_remap');eq('t2','zero','choice_ready');a.li('t7',2);eq('t2','t7','choice_ready');ck('t2',3,'cancel')
 a.label('choice_ready');a.sw('t2',36,'sp')
 read('t4',COMMAND_COUNTER,1)
 eq('t2','zero','counter_ready');a.li('t7',2);ne('t2','t7','counter_fc');a.li('t4',0xFD);a.j('counter_ready');a.nop()
 a.label('counter_fc');a.li('t4',0xFC)
 a.label('counter_ready');a.sw('t4',40,'sp');read('t4',COMMAND_PRIMARY,1);a.sw('t4',44,'sp')
 if receipt is not None:
  need(receipt%4==0 and 0x80200000<=receipt<=0x807FFF00,'explicit separate display receipt')
  a.li('t6',receipt);ld('t2',0,'t6');eq('t2','zero','display_inactive')
  a.li('t7',1);eq('t2','t7','display_clear');ck('t2',5,'cancel')
  a.label('display_clear');a.sw('zero',0,'t6')
  a.label('display_inactive')
 read('t2',CURRENT,2);read('t3',REPEAT,2)
 a.rr(37,'t4','t2','t3','or');eq('t4','zero','arm')
 ck('t2',0x80,'cancel');ck('t3',0x80,'cancel')
 ld('t2',0,'t0');ck('t2',7,'cancel');ld('t2',4,'t0');ne('t2','t1','cancel')
 ld('t2',GENERATION,'t0');eq('t2','zero','cancel')
 # Same logical choice, role and resulting command pair as release sample.
 for stackoff,stateoff in [(36,CHOICE),(40,EXPECTED_COUNTER),(32,ROLE),(44,PRIMARY)]:
  ld('t2',stackoff,'sp');ld('t3',stateoff,'t0');ne('t2','t3','cancel')
 a.li('t2',PREFIX);a.add('t3','t0',8)
 a.label('match');ld('t4',0,'t2');ld('t5',0,'t3');ne('t4','t5','cancel')
 a.add('t2','t2',4);a.add('t3','t3',4);a.add('t1','t1',-1);ne('t1','zero','match')
 a.li('t1',3);a.sw('t1',0,'t0');a.sw('zero',ADMISSION,'t0');diag(0x12)
 ld('t1',32,'sp');ne('t1','zero','enemy_accept');a.i(13,'a0','a0',0x20,'ori');a.j('out');a.nop()
 a.label('enemy_accept');a.i(13,'s3','s3',0x20,'ori');a.j('out');a.nop()
 a.label('arm');ld('t2',GENERATION,'t0');a.li('t7',0xFFFFFFFF);eq('t2','t7','cancel')
 a.add('t2','t2',1);a.sw('t2',GENERATION,'t0');a.sw('zero',ADMISSION,'t0');a.sw('t1',4,'t0')
 for stackoff,stateoff in [(36,CHOICE),(40,EXPECTED_COUNTER),(32,ROLE),(44,PRIMARY)]:
  ld('t2',stackoff,'sp');a.sw('t2',stateoff,'t0')
 a.li('t2',PREFIX);a.add('t3','t0',8)
 a.label('capture');ld('t4',0,'t2');a.sw('t4',0,'t3');a.add('t2','t2',4);a.add('t3','t3',4);a.add('t1','t1',-1);ne('t1','zero','capture')
 a.li('t1',7);a.sw('t1',0,'t0');a.j('out');a.nop()
 a.label('cancel');a.sw('zero',0,'t0');a.sw('zero',ADMISSION,'t0')
 a.label('out');ld('t1',32,'sp');ne('t1','zero','enemy_out')
 for role in ['player','enemy']:
  if role=='enemy':a.label('enemy_out')
  for i,r in enumerate(regs):ld(r,4*i,'sp')
  a.add('sp','sp',frame)
  if role=='player':
   a.i(15,'v0','zero',0x8013,'lui');a.lw('v0',0x3E88,'v0');a.j(0x800647BC);a.nop()
  else:
   a.rr(37,'s0','s3','v0','or');a.i(12,'v0','s0',0x20,'andi');a.j(0x800638B0);a.nop()
 # Callable initializer only. Integration must call on original root reset.
 # Clears phase/admission/depth; generation monotonically retained.
 a.label('root_reset');a.add('sp','sp',-8);a.sw('t0',0,'sp');a.li('t0',state)
 a.sw('zero',0,'t0');a.sw('zero',4,'t0');a.sw('zero',ADMISSION,'t0')
 ld('t0',0,'sp');a.add('sp','sp',8);a.jr('ra');a.nop()
 blob=a.finish();need(not(base<state+STATE_BYTES and state<base+len(blob)),'code/state disjoint')
 return blob,a.rows,a.labels
