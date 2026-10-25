# SPDX-License-Identifier: MIT
"""Optional private first-attempt diagnostics; never changes game/receipt state."""
from pathlib import Path
import importlib.util
p=Path(__file__).resolve().parents[1]/'music-cache/assembler.py'
s=importlib.util.spec_from_file_location('ex_diag_asm',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
BASE=0x8020D200; STATE=0x8021F000; SIZE=256; MAGIC=0x47445845; VERSION=2
BEGIN=0x12; REJECT=0xFFFF; COMPLETE=0x53

def event(a,code,enabled):
 if not enabled:return
 # Preserve all original registers, including t9 and ra used by this call.
 a.add('sp','sp',-16);a.i(43,'t9','sp',0,'sw');a.i(43,'ra','sp',4,'sw')
 a.li('t9',code);a.j(BASE,True);a.nop()
 a.i(35,'t9','sp',0,'lw');a.nop();a.i(35,'ra','sp',4,'lw');a.nop();a.add('sp','sp',16)

def emit(*, metadata=False):
 a=m.Assembler(BASE)
 def ld(r,o,b='t0',op=35):a.i(op,r,b,o,'load');a.nop()
 def st(r,o,b='t0'):a.i(43,r,b,o,'sw')
 def br(op,x,y,l):a.b(op,x,y,l);a.nop()
 def jump(l):a.j(l);a.nop()
 a.label('event');a.add('sp','sp',-32)
 for i,r in enumerate(['t0','t1','t2','t3','t4','t5','t6','t7']):st(r,i*4,'sp')
 a.li('t0',STATE);ld('t1',8);a.li('t2',BEGIN);br(4,'t9','t2','begin')
 a.li('t2',1);br(5,'t1','t2','out');ld('t1',16);br(5,'t1','zero','out')
 a.li('t2',REJECT);br(4,'t9','t2','reject')
 a.li('t2',COMPLETE);br(4,'t9','t2','complete')
 st('t9',12);jump('out')
 a.label('begin');br(5,'t1','zero','out');a.li('t1',MAGIC);st('t1',0);a.li('t1',VERSION);st('t1',4);a.li('t1',1);st('t1',8);st('t9',12);jump('out')
 a.label('complete');st('t9',12);a.li('t1',2);st('t1',8);jump('out')
 a.label('reject');ld('t1',12);st('t1',16)
 fields=[(20,0x80216048,35),(24,0x80133E88,35),(28,0x80133EA8,35),(32,0x80153C4C,35),(36,0x8014B260,35),(40,0x8014B270,35),(44,0x8014D710,35),(48,0x8014EBC8,35),(52,0x80133C4C,35),(60,0x80219004,35),(64,0x80219008,35),(68,0x80219000,35),(72,0x80219024,35),(76,0x80134018,37),(80,0x80134020,37),(84,0x80216000,35),(88,0x80216100,35)]
 for off,addr,op in fields:a.li('t2',addr);ld('t1',0,'t2',op);st('t1',off)
 # Never dereference an unbounded owner from diagnostic code.
 ld('t2',52);a.li('t1',0xffffffff);st('t1',56);a.li('t3',0x80000000);a.rr(43,'t4','t2','t3','sltu');br(5,'t4','zero','prefix');a.li('t3',0x801fff5f);a.rr(43,'t4','t3','t2','sltu');br(5,'t4','zero','prefix');ld('t1',160,'t2',36);st('t1',56)
 a.label('prefix');a.li('t2',0x80148C18);a.add('t3','t0',96);a.li('t4',16)
 a.label('copy');ld('t1',0,'t2');st('t1',0,'t3');a.add('t2','t2',4);a.add('t3','t3',4);a.add('t4','t4',-1);br(5,'t4','zero','copy')
 # Snapshot exact metadata operands; unlike later save-time RAM these are first-failure values.
 for off,addr,op in [(160,0x8014b27c,35),(164,0x8014b280,35),(168,0x8014b2ba,37),(172,0x8014b340,37),(176,0x8014b2fa,37),(180,0x8014b298,37),(184,0x8014b266,37),(188,0x8014b380,37),(192,0x8014b29a,37),(196,0x8014b268,37),(200,0x80133c34,35)]:
  a.li('t2',addr);ld('t1',0,'t2',op);st('t1',off)
 if metadata:
  dp=Path(__file__).resolve().with_name('metadata_diagnostics.py');ds=importlib.util.spec_from_file_location('ex_diag_metadata',dp);dm=importlib.util.module_from_spec(ds);ds.loader.exec_module(dm)
  dm.event(a,3,True)
 a.li('t1',1);st('t1',92)
 a.label('out')
 for i,r in enumerate(['t0','t1','t2','t3','t4','t5','t6','t7']):ld(r,i*4,'sp')
 a.add('sp','sp',32);a.jr('ra');a.nop()
 code=a.finish()
 if len(code)>0xE00:raise ValueError('diagnostic code reservation')
 return {'code':code,'entries':a.labels,'state':STATE,'state_bytes':SIZE,'bytes':len(code)}
