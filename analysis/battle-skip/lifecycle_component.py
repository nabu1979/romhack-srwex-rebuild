# SPDX-License-Identifier: MIT
"""EX authenticated commit/display handoff; emits no game/media installation.
Receipt: phase0, generation4, depth8, prefix16words at12; payload76..255.
phase: 0 empty,1 prepared,2 shortpath,3 leased,4 restored,5 consumed,6 fault.
Step(a0=receipt):0wait,1restored,2prelease reject,3fault. Step owns phase3/4.
"""
from control_component import Assembler,need,OPERAND,DEPTH,PREFIX,MAX_DEPTH,ADMISSION
COMMIT=0x8008EC18;COMMIT_OPERAND=0x80011F05;NESTED_RETURN=0x80011EA0

from diagnostics import event as diagnostic_event

def emit(base,receipt,step,control_state,index_state=None,*,diagnostics=False):
 for p in (base,receipt,step,control_state):need(p%4==0 and 0x80200000<=p<0x80800000,'explicit expanded RAM binding')
 a=Assembler(base)
 def diag(code):diagnostic_event(a,code,diagnostics)
 def ld(r,o,b):a.lw(r,o,b);a.nop()
 def read(r,p):a.li('t6',p);ld(r,0,'t6')
 def ne(x,y,l):a.b(5,x,y,l);a.nop()
 def eq(x,y,l):a.b(4,x,y,l);a.nop()
 def ck(r,n,l):a.li('t7',n);ne(r,'t7',l)
 # Preserve original arguments and caller-visible scratch on cooperative wait.
 regs=['v1','a0','a1','a2','a3','t0','t1','t2','t3','t4','t5','t6','t7','t8','t9','ra']
 a.label('commit');a.add('sp','sp',-88);a.sw('v0',84,'sp')
 for i,r in enumerate(regs):a.sw(r,16+4*i,'sp')
 a.li('t0',receipt);ld('t1',0,'t0')
 eq('t1','zero','original');a.li('t7',1);eq('t1','t7','original');a.li('t7',5);eq('t1','t7','consumed')
 a.li('t7',6);eq('t1','t7','wait')
 # Only selected,leased,restored may intercept; unknownphase is safetyfault.
 a.li('t7',2);eq('t1','t7','authenticate');a.li('t7',3);eq('t1','t7','authenticate');ck('t1',4,'fault')
 a.label('authenticate');diag(0x51);ld('t1',4,'t0');eq('t1','zero','fault');a.sw('t1',80,'sp')
 read('t1',OPERAND);ck('t1',COMMIT_OPERAND,'fault')
 ld('t1',8,'t0');a.i(11,'t2','t1',1,'sltiu');ne('t2','zero','fault');a.i(11,'t2','t1',MAX_DEPTH+1,'sltiu');eq('t2','zero','fault')
 a.add('t2','t1',1);read('t3',DEPTH);ne('t2','t3','fault')
 a.li('t2',PREFIX);a.add('t3','t0',12)
 a.label('prefix');ld('t4',0,'t2');ld('t5',0,'t3');ne('t4','t5','fault');a.add('t2','t2',4);a.add('t3','t3',4);a.add('t1','t1',-1);ne('t1','zero','prefix')
 ld('t1',0,'t2');ck('t1',NESTED_RETURN,'fault')
 diag(0x52);a.mov('a0','t0');a.j(step,True);a.nop()
 a.li('t0',receipt);ld('t1',4,'t0');ld('t2',80,'sp');ne('t1','t2','fault')
 read('t1',OPERAND);ck('t1',COMMIT_OPERAND,'fault')
 ld('t1',8,'t0');a.i(11,'t2','t1',1,'sltiu');ne('t2','zero','fault');a.i(11,'t2','t1',MAX_DEPTH+1,'sltiu');eq('t2','zero','fault')
 a.add('t2','t1',1);read('t3',DEPTH);ne('t2','t3','fault')
 a.li('t2',PREFIX);a.add('t3','t0',12)
 a.label('prefix_after');ld('t4',0,'t2');ld('t5',0,'t3');ne('t4','t5','fault');a.add('t2','t2',4);a.add('t3','t3',4);a.add('t1','t1',-1);ne('t1','zero','prefix_after')
 ld('t1',0,'t2');ck('t1',NESTED_RETURN,'fault')
 a.li('t7',1);eq('v0','t7','restored');a.li('t7',2);eq('v0','t7','rejected');a.li('t7',3);eq('v0','t7','fault');ne('v0','zero','fault')
 ld('t1',0,'t0');a.li('t7',2);eq('t1','t7','wait');ck('t1',3,'fault');a.j('wait');a.nop()
 a.label('restored');ld('t1',0,'t0');ck('t1',4,'fault');a.j('consume');a.nop()
 a.label('rejected');ld('t1',0,'t0');ck('t1',2,'fault')
 a.label('consume');diag(0x53);a.li('t1',5);a.sw('t1',0,'t0');a.j('original');a.nop()
 # Only the exact consumed transaction is a duplicate. Inactive phase5 has
 # no lease; an unrelated native commit must never be stalled by its tombstone.
 a.label('consumed');ld('t1',4,'t0');eq('t1','zero','consumed_foreign')
 read('t1',OPERAND);ck('t1',COMMIT_OPERAND,'consumed_foreign')
 ld('t1',8,'t0');a.i(11,'t2','t1',1,'sltiu');ne('t2','zero','consumed_foreign');a.i(11,'t2','t1',MAX_DEPTH+1,'sltiu');eq('t2','zero','consumed_foreign')
 a.add('t2','t1',1);read('t3',DEPTH);ne('t2','t3','consumed_foreign')
 a.li('t2',PREFIX);a.add('t3','t0',12)
 a.label('consumed_prefix');ld('t4',0,'t2');ld('t5',0,'t3');ne('t4','t5','consumed_foreign');a.add('t2','t2',4);a.add('t3','t3',4);a.add('t1','t1',-1);ne('t1','zero','consumed_prefix')
 ld('t1',0,'t2');ck('t1',NESTED_RETURN,'consumed_foreign')
 a.j('wait');a.nop()
 a.label('consumed_foreign');a.sw('zero',0,'t0');a.j('original');a.nop()
 a.label('fault');diag(0xFFFF);a.li('t0',receipt);a.li('t1',6);a.sw('t1',0,'t0')
 a.label('wait');a.li('v0',0);a.j('restore_wait');a.nop()
 a.label('original');ld('v0',84,'sp')
 for i,r in enumerate(regs):ld(r,16+4*i,'sp')
 a.add('sp','sp',88);a.j(COMMIT);a.nop()
 a.label('restore_wait')
 for i,r in enumerate(regs):ld(r,16+4*i,'sp')
 a.add('sp','sp',88);a.jr('ra');a.nop()
 # Original root entry adapter: cancel input, discard inactive prepared/
 # consumed receipt, quarantine active lease without restoring foreign data.
 if index_state is not None:need(index_state==0x8021E000,'Explicit EX index ownership')
 a.label('root');a.add('sp','sp',-16)
 for i,r in enumerate(['t0','t1','t2']):a.sw(r,4*i,'sp')
 if index_state is not None:
  a.li('t0',index_state);a.sw('zero',0,'t0');a.sw('zero',8,'t0')
 a.li('t0',control_state);a.sw('zero',0,'t0');a.sw('zero',4,'t0');a.sw('zero',ADMISSION,'t0')
 a.li('t0',receipt);ld('t1',0,'t0');eq('t1','zero','root_restore')
 a.li('t2',1);eq('t1','t2','root_clear');a.li('t2',5);eq('t1','t2','root_clear')
 a.li('t1',6);a.sw('t1',0,'t0');a.j('root_restore');a.nop()
 a.label('root_clear');a.sw('zero',0,'t0')
 a.label('root_restore')
 for i,r in enumerate(['t0','t1','t2']):ld(r,4*i,'sp')
 a.add('sp','sp',16);a.i(15,'v0','zero',0x8001,'lui');a.lw('v0',0x5F8,'v0');a.j(0x80062958);a.nop()
 blob=a.finish();need(len(blob)<=0x800,'lifecycle glue reservation overflow')
 return blob,a.rows,a.labels
