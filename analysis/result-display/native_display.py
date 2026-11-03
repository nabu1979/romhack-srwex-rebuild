# SPDX-License-Identifier: MIT
"""EX ordinary-HP candidate, adapted from self-authored SRW3 numeric controller.
EX bindings are independently authenticated; no original assets or media writer.
No window-template hook is emitted without independent EX binding proof.
"""
from pathlib import Path
import importlib.util, struct
_dp=Path(__file__).resolve().parents[1]/'battle-skip/diagnostics.py'
_ds=importlib.util.spec_from_file_location('ex_display_diagnostics',_dp);_dm=importlib.util.module_from_spec(_ds);_ds.loader.exec_module(_dm)
P=Path(__file__).resolve().parents[1]/'music-cache/assembler.py'
s=importlib.util.spec_from_file_location('ex_display_assembler',P);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
STATE_BYTES=5376
EXTRA_DESC=4900; DESC_BYTES=644
GPU_PACKETS=(0x80190a1c,0x8019001c); GPU_BYTES=5120
GPU_BACKUP=(0x80260000,0x80260a00)  # CPU-only copies; never submitted to DMA
DRAW_SYNC=0x800fe7c4
MISS_SCRIPT=bytes((0xfb,0,1,0xbf,3,0xc0,0xb5,0xc3,45,0xf5,0x80,0xff))

def miss_descriptors():
 """Authored F 3x5 MISS runs, native atlas white/black; no game pixel payload."""
 rows=((5,7,7,5,5),(7,2,2,2,7),(7,4,7,1,7),(7,4,7,1,7))
 out=bytearray()
 for foreground in range(2):
  for c,letter in enumerate(rows):
   for y,bits in enumerate(letter):
    x=0
    while x<3:
     if not bits&(4>>x):x+=1;continue
     w=1
     while x+w<3 and bits&(4>>(x+w)):w+=1
     out.extend(struct.pack("<HH4BhhH",5,13,99,230 if foreground else 231,w,1,7-c*4-x-(1-foreground),10-y-(1-foreground),1));x+=w
 out[-2:]=b"\0\0"
 assert len(out)==DESC_BYTES
 return bytes(out)

ZERO_META=4816  # 56-byte backup of original descriptor bank3 rows1..4
CODE_BASE=0x80202000;STATE_BASE=0x80217000;PAYLOAD_BASE=0x80219100
CAPTURE=0x80219000;SOURCE_BASE_OFFSET=36;BANK_BASE_OFFSET=44;RENDER_EPOCH_OFFSET=48;RENDER_BASE=0x80250000;HEADER=4224;QUEUE=4304
# Request: two 12-byte Side {actor:u16,damage:u16,hp:u16,miss:u16,raw:u32};
# display mask +24, recovery mask +28, receipt pointer +32, receipt generation +36,
# pointer to private original descriptor238+palette544+zero-descriptor56 payload +40.
REQUEST_BYTES=44
PHASE=0;TICKS=4;DELAY=8;SEEN=12;SIDE=16;MASK=20;RECOVERY=24
REQUEST=32;GLOBALS=80;RESULTS=144;SELECTED=160;POOL=176;META=2736
LEASED=[(0x8014e978,8),(0x80133ee0,1),(0x80133f78,4),(0x80133dc0,12),(0x80134028,8),(0x8014f3f2,6),(0x80133ebc,1),(0x80133f40,4),(0x8014b274,8)]
# Before-metadata image is1326B; remaining room reserved for caller/invariant data.
assert META+1326<=STATE_BYTES

def emit(code_base=CODE_BASE,state_base=STATE_BASE,payload_base=PAYLOAD_BASE,*,bank_valid=None,roots_valid=None,diagnostics=False):
 for entry in (bank_valid,roots_valid):
  if entry is None or entry%4 or not 0x80205000<=entry<0x80206000:raise ValueError("Explicit EX capture bank/root validator entry required")
 if payload_base != PAYLOAD_BASE:raise ValueError('Authenticated EX capture payload only')
 if code_base%4 or state_base%16:raise ValueError('code/state alignment')
 a=m.Assembler(code_base)
 def diag(code):_dm.event(a,code,diagnostics)
 def ld(r,off=0,b='t0',width=4):a.i({1:36,2:37,4:35}[width],r,b,off,'load');a.nop()
 def st(r,off=0,b='t0',width=4):a.i({1:40,2:41,4:43}[width],r,b,off,'store')
 def eq(x,y,l):a.b(4,x,y,l);a.nop()
 def ne(x,y,l):a.b(5,x,y,l);a.nop()
 def jump(l):a.j(l);a.nop()
 def call(l):a.j(l,True);a.nop()
 def constcheck(r,v,l='reject'):a.li('t9',v);ne(r,'t9',l)
 def readabs(r,addr,width=4):a.li('t0',addr);ld(r,0,'t0',width)
 def writeabs(r,addr,width=4):a.li('t0',addr);st(r,0,'t0',width)
 def setabs(addr,v,width=4):a.li('t1',v);writeabs('t1',addr,width)
 def copy(dst,src,n):a.li('a0',dst);a.li('a1',src);a.li('a2',n);call('copy')
 def unpack_idempotent(fail,stable=False):
  # Native FB0C calls unit unpack, which ORs this scenario flag. Admit only
  # already-set same-owner flags: native write remains an idempotent no-op.
  readabs('t1',0x80133c3c);constcheck('t1',0x8019a068,fail)
  ld('t3',0,'t1',2)
  if stable:
   ld('t2',4872,'s0',2);ne('t3','t2',fail)
  readabs('t2',0x8011a918,2);constcheck('t2',0x1ff,fail)
  a.add('t3','t3',0x1ff);mask('t3',0xffff)
  a.shift(2,'t2','t3',3,'srl');a.li('t0',0x8014e2d0);a.rr(33,'t0','t0','t2','addu')
  ld('t1',0,'t0',1);mask('t3',7);a.li('t2',1);a.rr(4,'t2','t3','t2','sllv')
  a.rr(36,'t1','t1','t2','and');eq('t1','zero',fail)
 def bankaddr(r,offset):
  # Only our HP tasks use the same-epoch private CPU-script snapshot.
  # The original VM/source pointer is never changed.
  a.li(r,CAPTURE+BANK_BASE_OFFSET);ld(r,0,r);a.add(r,r,offset)
 def mask(r,n):a.i(12,r,r,n,'andi')
 # o32 frame: outgoing args16 + preserved s0..s5,ra28 + padding4.
 a.label('step');a.add('sp','sp',-48)
 for i,r in enumerate(['s0','s1','s2','s3','s4','s5','ra']):st(r,16+4*i,'sp')
 a.li('s0',state_base);a.add('s1','s0',REQUEST);constcheck('a0',0x80216100,'fault');ld('t1',REQUEST+32,'s0');ne('a0','t1','fault');a.mov('s5','a0')
 # Receipt header and private payload cannot change while this display owns it.
 for off in range(4,76,4):
  ld('t1',off,'s5');ld('t2',HEADER+off,'s0');ne('t1','t2','fault')
 for off in range(0,REQUEST_BYTES,4):
  ld('t1',76+off,'s5');ld('t2',REQUEST+off,'s0');ne('t1','t2','fault')
 ld('s2',PHASE,'s0');a.li('t1',7);eq('s2','t1','done');a.li('t1',8);eq('s2','t1','fault')
 call('capture_ready');ne('v0','zero','capture_step_ok');eq('s2','zero','reject');jump('fault')
 a.label('capture_step_ok');eq('s2','zero','start')
 call(roots_valid);eq('v0','zero','fault')
 call('identity');eq('v0','zero','fault')
 ld('t1',0,'s5');constcheck('t1',3,'fault')
 ld('t1',TICKS,'s0');a.add('t1','t1',1);st('t1',TICKS,'s0');a.i(11,'t2','t1',3601,'sltiu');eq('t2','zero','fault')
 # Original result bytes remain immutable until the caller executes89/05.
 a.li('t0',0x80134018);a.add('t3','s0',RESULTS)
 for off in range(0,16,4):ld('t1',off,'t0');ld('t2',off,'t3');ne('t1','t2','fault')
 # Preserve the two raw records through asynchronous original scripts.
 for j in range(2):
  ld('t0',REQUEST+12*j+8,'s0');a.add('t3','s0',4096+j*32);a.li('t4',30);a.label(f'raw_check_{j}')
  ld('t1',0,'t0',1);ld('t2',0,'t3',1);ne('t1','t2','fault');a.add('t0','t0',1);a.add('t3','t3',1);a.add('t4','t4',-1);ne('t4','zero',f'raw_check_{j}')
 readabs('t1',0x80153c4c);constcheck('t1',0x8005511c,'fault')
 readabs('t1',0x8014b270);constcheck('t1',0x8018661c,'fault')
 readabs('t1',0x8014b262,2);constcheck('t1',64,'fault')
 readabs('t1',0x8014b264,2);constcheck('t1',64,'fault')
 for off,value in [(0,GPU_PACKETS[0]),(4,GPU_PACKETS[1])]:
  readabs('t1',0x8014b274+off);constcheck('t1',value,'fault')
 call('scan');# v0 live; v1 observed gauge/number/zero mask
 a.mov('s3','v0');ld('t1',SEEN,'s0');a.rr(37,'t1','t1','v1','or');st('t1',SEEN,'s0')
 for phase,label in [(1,'gauge'),(2,'number_start'),(3,'number'),(4,'retire'),(5,'miss')]:a.li('t1',phase);eq('s2','t1',label)
 jump('fault')
 a.label('start')
 ld('t1',0,'s5');constcheck('t1',2,'fault')
 call(bank_valid);eq('v0','zero','reject')
 call('identity');eq('v0','zero','reject')
 a.li('t0',0x80134018);a.add('t3','s0',RESULTS)
 for off in range(0,16,4):ld('t1',off,'t0');ld('t2',off,'t3');ne('t1','t2','reject')
 ld('t1',24,'s1');eq('t1','zero','miss_only')
 call('preflight');eq('v0','zero','reject')
 # Native packets stay inside the game's 2MiB DMA window.
 # Quiesce old GPU reads before borrowing their bytes, then recheck ownership.
 a.li('a0',0);call(DRAW_SYNC);ne('v0','zero','reject')
 call(bank_valid);eq('v0','zero','reject')
 call('identity');eq('v0','zero','reject')
 call('preflight');eq('v0','zero','reject')
 for j in range(2):
  ld('t0',8+j*12,'s1');ld('t1',0x16,'t0',2);ld('t2',4+j*12,'s1',2);ne('t1','t2','reject')
 ld('t1',24,'s1');mask('t1',3);eq('t1','zero','reject');st('t1',MASK,'s0');ld('t1',28,'s1');st('t1',RECOVERY,'s0')
 a.add('a0','s0',REQUEST);a.mov('a1','s1');a.li('a2',REQUEST_BYTES);call('copy')
 copy(state_base+POOL,0x8018661c,2560)
 copy(state_base+QUEUE,0x8014b468,512)
 copy(state_base+ZERO_META,0x8018e42a,56)
 copy(state_base+EXTRA_DESC,0x8018ee02+238,DESC_BYTES-238)
 copy(state_base+META,0x8018ee02,238);copy(state_base+META+238,0x8018d4dc,544);copy(state_base+META+782,0x8019e000,544)
 a.li('a0',0);call('lease_globals');off=sum(n for _,n in LEASED)
 readabs('t1',0x8014b464);mask('t1',7);st('t1',GLOBALS+off,'s0')
 for original,backup in zip(GPU_PACKETS,GPU_BACKUP):copy(backup,original,GPU_BYTES//2)
 copy(state_base+RESULTS,0x80134018,16)
 for j in range(2):
  a.add('a0','s0',4096+j*32);ld('a1',REQUEST+12*j+8,'s0');a.li('a2',30);call('copy')

 ld('t0',REQUEST+32,'s0');a.li('t1',3);st('t1',0,'t0')
 # Install same-epoch naturally captured EX metadata; no pixels copied.
 ld('s4',REQUEST+40,'s0');a.li('a0',0x8018ee02);a.mov('a1','s4');a.li('a2',238);call('copy')
 a.li('a0',0x8018d4dc);a.add('a1','s4',238);a.li('a2',544);call('copy')
 a.li('a0',0x8018e42a);a.add('a1','s4',782);a.li('a2',56);call('copy')
 a.li('a0',0x8019e000);a.add('a1','s4',238);a.li('a2',512);call('copy')
 # Exact original task reset routine; callee-saved loop registers survive original ABI.
 a.li('s4',0x8018661c);a.li('s5',64);a.label('reset_pool');a.mov('a0','s4');call(0x80058134);a.add('s4','s4',40);a.add('s5','s5',-1);ne('s5','zero','reset_pool')
 setabs(0x80153c4c,0x8005511c);readabs('t1',0x8014b260,2);a.i(13,'t1','t1',1,'ori');writeabs('t1',0x8014b260,2)
 st('zero',TICKS,'s0');st('zero',SIDE,'s0');ld('t1',MASK,'s0');mask('t1',1);ne('t1','zero','setup');a.li('t1',1);st('t1',SIDE,'s0')
 a.label('setup');st('zero',SEEN,'s0');st('zero',DELAY,'s0');ld('s4',SIDE,'s0');a.shift(0,'t1','s4',3,'sll');a.shift(0,'t2','s4',2,'sll');a.rr(33,'s5','t1','t2','addu');a.add('s5','s5',REQUEST);a.rr(33,'s5','s5','s0','addu')
 ld('t1',2,'s5',2);ld('t2',RECOVERY,'s0');a.emit(m.R['s4']<<21|m.R['t2']<<16|m.R['t2']<<11|6,'srlv t2,t2,s4');mask('t2',1);ne('t2','zero','entry_positive');a.rr(35,'t1','zero','t1','subu');a.label('entry_positive');writeabs('t1',0x8014e978);ld('t1',0,'s5',2);writeabs('t1',0x8014e97c,2);setabs(0x8014e97e,0x37,2)
 for addr,val,w in [(0x80133ebc,1,1),(0x80133f40,0x110230d2,4),(0x80133ee0,0x38,1),(0x80133f78,0x10d830d7,4)]:setabs(addr,val,w)
 readabs('t1',0x8014b464);a.li('t2',0xfffffff8);a.rr(36,'t1','t1','t2','and');writeabs('t1',0x8014b464)
 # Restore captured numeric descriptors for each side after any MISS chain.
 ld('a1',REQUEST+40,'s0');a.li('a0',0x8018ee02);a.li('a2',238);call('copy')
 call('normalize_f_metadata')
 ld('t1',6,'s5',2);ne('t1','zero','begin_miss')
 ld('t1',2,'s5',2);eq('t1','zero','number_start');a.li('t1',1);st('t1',PHASE,'s0');bankaddr('a0',0x15b1);call('enqueue');eq('v0','zero','fault');jump('wait')
 a.label('begin_miss');a.li('a0',0x8018ee02);a.addr('a1','miss_descriptors');a.li('a2',DESC_BYTES);call('copy')
 a.li('a0',0x30);a.li('a1',0xd2);call(0x80058fb4);constcheck('v0',0x8018d680,'fault');a.mov('a1','v0');a.li('a0',0x1102);a.li('a2',1);call(0x80058af0)
 a.li('t1',5);st('t1',PHASE,'s0');a.addr('a0','miss_script');call('enqueue');eq('v0','zero','fault')
 jump('wait')
 a.label('gauge');ld('t1',SEEN,'s0');mask('t1',2);eq('t1','zero','wait');readabs('t1',0x8014b464);mask('t1',2);eq('t1','zero','wait');a.li('a0',0x31);a.li('a1',0);call(0x80058fb4);constcheck('v0',0x8018d6dc,'fault');a.mov('a1','v0');a.li('a0',0x1100);a.li('a2',0x10);call(0x80058af0);a.li('t1',2);st('t1',PHASE,'s0');jump('wait')
 a.label('number_start');bankaddr('a0',0x133a);call('enqueue');eq('v0','zero','fault');a.li('t1',3);st('t1',PHASE,'s0');jump('wait')
 a.label('miss');ld('t1',SEEN,'s0');mask('t1',4);eq('t1','zero','wait');jump('number_complete')
 a.label('number');ld('t1',SEEN,'s0');mask('t1',1);eq('t1','zero','wait');a.label('number_complete');readabs('t1',0x8014b464);mask('t1',1);eq('t1','zero','wait');a.li('a0',0x30);a.li('a1',0xe2);call(0x80058fb4);constcheck('v0',0x8018d6a0,'fault');a.mov('a1','v0');a.li('a0',0x1102);a.li('a2',1);call(0x80058af0);a.li('t1',4);st('t1',PHASE,'s0');st('zero',DELAY,'s0');jump('wait')
 a.label('retire');a.li('t2',10)
 a.label('retire_common');ld('t1',DELAY,'s0');a.add('t1','t1',1);st('t1',DELAY,'s0');a.rr(43,'t3','t1','t2','sltu');ne('t3','zero','wait');ne('s3','zero','wait');readabs('t1',0x8014b668,1);ne('t1','zero','wait')
 ld('t1',SIDE,'s0');ne('t1','zero','restore');ld('t1',MASK,'s0');mask('t1',2);eq('t1','zero','restore');a.li('t1',1);st('t1',SIDE,'s0');jump('setup')
 a.label('restore')
 readabs('t1',0x80122758);constcheck('t1',0x80122718,'fault')
 readabs('t1',0x80122754);constcheck('t1',0x80100c98,'fault')
 a.li('a0',0);call(DRAW_SYNC);ne('v0','zero','fault')
 call(roots_valid);eq('v0','zero','fault')
 call('identity');eq('v0','zero','fault')
 readabs('t1',0x8014b270);constcheck('t1',0x8018661c,'fault')
 for addr in (0x8014b262,0x8014b264):
  readabs('t1',addr,2);constcheck('t1',64,'fault')
 call('scan');ne('v0','zero','fault')
 readabs('t1',0x8014b668,1);ne('t1','zero','fault')
 for off,value in [(0,GPU_PACKETS[0]),(4,GPU_PACKETS[1])]:
  readabs('t1',0x8014b274+off);constcheck('t1',value,'fault')
 readabs('t1',0x80153c4c);constcheck('t1',0x8005511c,'fault')
 for original,backup in zip(GPU_PACKETS,GPU_BACKUP):copy(original,backup,GPU_BYTES//2)
 copy(0x8018661c,state_base+POOL,2560)
 copy(0x8014b468,state_base+QUEUE,512)
 a.li('a0',1);call('lease_globals');off=sum(n for _,n in LEASED)
 readabs('t1',0x8014b464);a.li('t2',0xfffffff8);a.rr(36,'t1','t1','t2','and');ld('t2',GLOBALS+off,'s0');a.rr(37,'t1','t1','t2','or');writeabs('t1',0x8014b464)
 setabs(0x80153c4c,0);readabs('t1',0x8014b260,2);a.li('t2',0xfffe);a.rr(36,'t1','t1','t2','and');writeabs('t1',0x8014b260,2)
 copy(0x8018e42a,state_base+ZERO_META,56)
 copy(0x8018ee02+238,state_base+EXTRA_DESC,DESC_BYTES-238)
 copy(0x8018ee02,state_base+META,238);copy(0x8018d4dc,state_base+META+238,544);copy(0x8019e000,state_base+META+782,544)
 a.li('t1',15);st('t1',28,'s0');a.li('t1',7);st('t1',PHASE,'s0');jump('wait') # one frame for original CLUT restoration
 a.label('miss_only');a.li('t1',7);st('t1',PHASE,'s0');ld('t0',REQUEST+32,'s0');a.li('t1',4);st('t1',0,'t0');a.li('v0',1);jump('return')
 a.label('done');ld('t0',REQUEST+32,'s0');ld('t1',0,'t0');a.li('t2',4);eq('t1','t2','done_ready');constcheck('t1',3,'fault');st('t2',0,'t0');a.label('done_ready');a.li('v0',1);jump('return')
 a.label('reject');a.li('v0',2);jump('return')
 a.label('fault');diag(0xFFFF);a.li('t1',8);st('t1',PHASE,'s0');a.li('v0',3);jump('return')
 a.label('wait');a.li('v0',0)
 a.label('return')
 for i,r in enumerate(['s0','s1','s2','s3','s4','s5','ra']):ld(r,16+4*i,'sp')
 a.add('sp','sp',48);a.jr('ra');a.nop()
 # Table-driven original-global backup/restore; no additional writable ranges.
 a.label('lease_globals');a.add('sp','sp',-40)
 for i,r in enumerate(['s2','s3','s4','s5','ra']):st(r,16+4*i,'sp')
 a.mov('s2','a0');a.li('s3',len(LEASED));a.addr('s4','global_spans');a.add('s5','s0',GLOBALS)
 a.label('global_loop');ld('t2',0,'s4');ld('a2',4,'s4');eq('s2','zero','global_save');a.mov('a0','t2');a.mov('a1','s5');jump('global_copy');a.label('global_save');a.mov('a0','s5');a.mov('a1','t2');a.label('global_copy');a.rr(33,'s5','s5','a2','addu');call('copy');a.add('s4','s4',8);a.add('s3','s3',-1);ne('s3','zero','global_loop')
 for i,r in enumerate(['s2','s3','s4','s5','ra']):ld(r,16+4*i,'sp')
 a.add('sp','sp',40);a.jr('ra');a.nop()
 # Leaf bytecopy supports unaligned descriptor addresses.
 a.label('copy');eq('a2','zero','copy_done');a.label('copy_loop');ld('t1',0,'a1',1);st('t1',0,'a0',1);a.add('a0','a0',1);a.add('a1','a1',1);a.add('a2','a2',-1);ne('a2','zero','copy_loop');a.label('copy_done');a.jr('ra');a.nop()
 # Exact F2B4 pending-record shape; untouched tail bytes14/15.
 a.label('enqueue');readabs('t1',0x8014b668,1);a.i(11,'t2','t1',32,'sltiu');eq('t2','zero','q_failure');a.li('t0',0x8014b468);a.li('t3',32);a.li('t2',255);a.label('q_find');ld('t1',1,'t0',1);eq('t1','t2','q_free');a.add('t0','t0',16);a.add('t3','t3',-1);ne('t3','zero','q_find');a.label('q_failure');a.li('v0',0);a.jr('ra');a.nop()
 a.label('q_free');a.li('t1',0x8000);st('t1',0,'t0');st('a0',4,'t0');st('zero',8,'t0');a.li('t1',0xf011);st('t1',12,'t0',2);a.li('t0',0x8014b668);ld('t1',0,'t0',1);a.add('t1','t1',1);st('t1',0,'t0',1);a.li('v0',1);a.jr('ra');a.nop()
 # Active pool may contain only our original MAP roots/descendants. No original task deletion.
 a.label('scan');a.li('v0',0);a.li('v1',0);a.li('t0',0x8018661c);a.li('t3',64)
 a.label('scan_row');ld('t1',0,'t0');mask('t1',1);eq('t1','zero','scan_next');a.li('v0',1);ld('t4',16,'t0');ld('t5',20,'t0')
 # Every nonzero executable stream must remain within admitted original roots.
 a.li('t6',0)
 for reg in ['t4','t5']:
  eq(reg,'zero',f'{reg}_complete')
  for idx,(lo,hi,bit) in enumerate([(0x133a,0x13f0,1),(0x15b1,0x1653,2),('miss_script','miss_script_end',4)]):
   nxt=f'scan_{reg}_{idx}';(a.addr if isinstance(lo,str) else bankaddr)('t7',lo);a.rr(43,'t8',reg,'t7','sltu');ne('t8','zero',nxt);(a.addr if isinstance(hi,str) else bankaddr)('t7',hi);a.rr(43,'t8',reg,'t7','sltu');eq('t8','zero',nxt);a.li('t6',1);a.i(13,'v1','v1',bit,'ori');jump(f'{reg}_complete');a.label(nxt)
  jump('scan_bad');a.label(f'{reg}_complete')
 eq('t6','zero','scan_bad')
 a.label('scan_next');a.add('t0','t0',40);a.add('t3','t3',-1);ne('t3','zero','scan_row')
 a.li('t0',0x8014b468);a.li('t3',32);a.li('t2',255);a.label('scan_queue');ld('t1',1,'t0',1);eq('t1','t2','scan_queue_next');a.li('v0',1);ld('t4',4,'t0');a.li('t6',0)
 for idx,(lo,hi) in enumerate([(0x133a,0x13f0),(0x15b1,0x1653),('miss_script','miss_script_end')]):
  nxt=f'queue_range_{idx}';(a.addr if isinstance(lo,str) else bankaddr)('t7',lo);a.rr(43,'t8','t4','t7','sltu');ne('t8','zero',nxt);(a.addr if isinstance(hi,str) else bankaddr)('t7',hi);a.rr(43,'t8','t4','t7','sltu');eq('t8','zero',nxt);a.li('t6',1);a.label(nxt)
 eq('t6','zero','scan_bad');a.label('scan_queue_next');a.add('t0','t0',16);a.add('t3','t3',-1);ne('t3','zero','scan_queue');a.jr('ra');a.nop()
 a.label('scan_bad');# tail exit via controller frame; do not overwrite foreign state
 jump('fault')
 a.label('preflight')
 unpack_idempotent('preflight_no')
 for addr,value in [(0x8014b274,0x80190a1c),(0x8014b278,0x8019001c),(0x80122758,0x80122718),(0x80122754,0x80100c98)]:
  readabs('t1',addr);constcheck('t1',value,'preflight_no');diag(0xB2)
 # Reject before any mutation if original renderer/queue is owned or disabled.
 readabs('t1',0x80153c4c);ne('t1','zero','preflight_no')
 diag(0xB3);readabs('t1',0x8014b260,2);mask('t1',1);ne('t1','zero','preflight_no')
 readabs('t1',0x8014b270);constcheck('t1',0x8018661c,'preflight_no')
 readabs('t1',0x8014b262,2);constcheck('t1',64,'preflight_no')
 readabs('t1',0x8014b264,2);constcheck('t1',64,'preflight_no')
 readabs('t1',0x8014b668,1);ne('t1','zero','preflight_no')
 diag(0xB5);readabs('t1',0x8014d710);mask('t1',0x34);ne('t1','zero','preflight_no')
 diag(0xB6);readabs('t1',0x8014ebc8);mask('t1',0x200);eq('t1','zero','preflight_no')
 diag(0xB7);readabs('t0',0x80133c4c);a.li('t2',0x80000000);a.rr(43,'t1','t0','t2','sltu');ne('t1','zero','preflight_no');a.li('t2',0x801fff5f);a.rr(43,'t1','t2','t0','sltu');ne('t1','zero','preflight_no');ld('t1',0xa0,'t0',1);mask('t1',4);ne('t1','zero','preflight_no')
 # No pre-existing active task or occupied queue may be borrowed.
 diag(0xB4);a.li('t0',0x8018661c);a.li('t3',64);a.label('check_pool');ld('t1',0,'t0');mask('t1',1);ne('t1','zero','preflight_no');a.add('t0','t0',40);a.add('t3','t3',-1);ne('t3','zero','check_pool')
 a.li('t0',0x8014b468);a.li('t3',32);a.li('t2',255);a.label('check_queue');ld('t1',1,'t0',1);ne('t1','t2','preflight_no');a.add('t0','t0',16);a.add('t3','t3',-1);ne('t3','zero','check_queue')
 # Exact EX bank tables and capacities: independently decoded EX layout.
 diag(0xB8)
 for addr,value,width in [(0x8014b27c,0x8018e41c,4),(0x8014b280,0x8018d41c,4),(0x8014b2c0,0,2),(0x8014b340,96,2),(0x80133c34,0x8019c000,4)]:
  readabs('t1',addr,width);constcheck('t1',value,'preflight_no')
 for off,minimum in [(160,198),(56,198),(288,272),(58,368)]:
  readabs('t1',0x8014b260+off,2);a.i(11,'t2','t1',minimum,'sltiu');ne('t2','zero','preflight_no')
 # Original allocation capacities; installed extents must stay within them.
 for off,value in [(6,512),(8,2048)]:
  readabs('t1',0x8014b260+off,2);a.li('t2',value);a.rr(43,'t3','t2','t1','sltu');ne('t3','zero','preflight_no')
 for count,total,capoff,start in [(160,56,6,0),(288,58,8,96)]:
  readabs('t1',0x8014b260+count,2);a.add('t2','t1',start);readabs('t1',0x8014b260+total,2)
  a.rr(43,'t3','t1','t2','sltu');ne('t3','zero','preflight_no');readabs('t2',0x8014b260+capoff,2);a.rr(43,'t3','t2','t1','sltu');ne('t3','zero','preflight_no')
 readabs('t1',0x8014d710);mask('t1',0x2000);ne('t1','zero','preflight_no')
 a.li('v0',1);a.jr('ra');a.nop();a.label('preflight_no');diag(0xFFFF);a.li('v0',0);a.jr('ra');a.nop()
 # Identity recheck at lease time; postlude may have changed resources but
 # actor/raw ownership and HP must still match the prepared ordinary request.
 a.label('identity')
 unpack_idempotent('identity_no',stable=True)
 readabs('t1',0x80133fbc,2);ld('t2',4188,'s0',2);ne('t1','t2','identity_no')
 readabs('t1',0x80133c38);constcheck('t1',0x8019a218,'identity_no')
 readabs('t1',0x80133c44);constcheck('t1',0x8019ac28,'identity_no')
 for side in range(2):
  readabs('t1',0x80133f0c+1-side,1);ld('t2',REQUEST+side*12,'s0',2);ne('t1','t2','identity_no')
  a.shift(0,'t1','t1',4,'sll');a.li('t0',0x8019a218);a.rr(33,'t0','t0','t1','addu')
  ld('t1',0,'t0',1);a.li('t2',255);eq('t1','t2','identity_no');ld('t1',8,'t0',1);ne('t1','t2','identity_no')
  ld('t1',4,'t0');a.li('t2',0x10000004);a.rr(36,'t1','t1','t2','and');ne('t1','zero','identity_no')
  ld('t1',2,'t0',1);a.i(11,'t2','t1',74,'sltiu');eq('t2','zero','identity_no')
  a.shift(0,'t2','t1',5,'sll');a.shift(0,'t1','t1',1,'sll');a.rr(35,'t2','t2','t1','subu');a.li('t0',0x8019ac28);a.rr(33,'t0','t0','t2','addu')
  ld('t1',REQUEST+side*12+8,'s0');ne('t1','t0','identity_no')
  ld('t1',22,'t0',2);ld('t2',REQUEST+side*12+4,'s0',2);ne('t1','t2','identity_no')
 a.li('v0',1);a.jr('ra');a.nop();a.label('identity_no');a.li('v0',0);a.jr('ra');a.nop()
 a.label('capture_ready')
 readabs('t1',CAPTURE+4);constcheck('t1',1,'capture_no');readabs('t1',CAPTURE+8);constcheck('t1',1,'capture_no')
 readabs('t1',CAPTURE);eq('t1','zero','capture_no');ld('t2',4184,'s0');ne('t1','t2','capture_no')
 readabs('t2',CAPTURE+32);ne('t1','t2','capture_no')
 readabs('t2',CAPTURE+RENDER_EPOCH_OFFSET);ne('t1','t2','capture_no')
 readabs('t2',CAPTURE+BANK_BASE_OFFSET);constcheck('t2',RENDER_BASE,'capture_no')
 # Only the proven complete21-row closure is admitted; nonzero chains fallback.
 for name,offset,count in [('number',0,17),('zero',782,4)]:
  a.li('t0',payload_base+offset+12);a.li('t2',count);a.label('capture_chain_'+name)
  ld('t1',0,'t0',2);ne('t1','zero','capture_no');a.add('t0','t0',14);a.add('t2','t2',-1);ne('t2','zero','capture_chain_'+name)
 # Normalize only independently verified EX original metadata fields.
 for off in range(2,157,14):readabs('t1',payload_base+off,2);constcheck('t1',16,'capture_no')
 for off in (658,690,722):readabs('t1',payload_base+off,2);constcheck('t1',0xffbd,'capture_no')
 a.li('v0',1);a.jr('ra');a.nop()
 a.label('capture_no');a.li('v0',0);a.jr('ra');a.nop()
 # prepare(a0 control96,a1 receipt256): header belongs to lifecycle wrapper.
 # Only private state and receipt payload+76 are written, never game state.
 a.label('prepare');a.add('sp','sp',-48)
 for i,r in enumerate(['s0','s1','s2','s3','s4','s5','ra']):st(r,16+4*i,'sp')
 diag(0xB1);a.li('s0',state_base);a.mov('s1','a0');a.mov('s5','a1');constcheck('s1',0x80216000,'prepare_no');constcheck('s5',0x80216100,'prepare_no')
 ld('t1',PHASE,'s0');eq('t1','zero','prepare_idle');a.li('t2',7);ne('t1','t2','prepare_no');ld('t1',28,'s0');ne('t1','zero','prepare_no')
 a.label('prepare_idle');ld('t1',0,'s1');constcheck('t1',3,'prepare_no');ld('t1',0,'s5');constcheck('t1',1,'prepare_no')
 ld('t1',72,'s1');eq('t1','zero','prepare_no');ld('t2',4,'s5');ne('t1','t2','prepare_no')
 ld('t1',4,'s1');ld('t2',8,'s5');ne('t1','t2','prepare_no');eq('t1','zero','prepare_no');a.i(11,'t2','t1',16,'sltiu');eq('t2','zero','prepare_no')
 a.mov('t5','t1');a.add('t3','s1',8);a.add('t4','s5',12);a.label('prepare_prefix')
 ld('t1',0,'t3');ld('t2',0,'t4');ne('t1','t2','prepare_no');a.add('t3','t3',4);a.add('t4','t4',4);a.add('t5','t5',-1);ne('t5','zero','prepare_prefix')
 call('preflight');eq('v0','zero','prepare_no')
 readabs('t1',0x8019a068,2);st('t1',4872,'s0',2)
 diag(0xB9);call(bank_valid);eq('v0','zero','prepare_no')
 diag(0xBA);readabs('t1',CAPTURE);st('t1',4184,'s0');call('capture_ready');eq('v0','zero','prepare_no')
 # Native calc excludes exactly FB/FC/FD from weapon-index processing.
 # Do not invent a32-weapon bound. Authenticated original UI supplies index.
 diag(0xBB);readabs('t1',0x80133fbc,2);st('t1',4188,'s0',2);a.i(12,'t2','t1',255,'andi');a.i(11,'t2','t2',251,'sltiu');eq('t2','zero','prepare_no')
 a.shift(2,'t1','t1',8,'srl');a.i(11,'t2','t1',251,'sltiu');ne('t2','zero','command_ok')
 # FB original calc bypasses counter work; only admit its completely empty record.
 a.li('t2',251);eq('t1','t2','counter_passive');a.li('t2',252);eq('t1','t2','counter_passive');a.li('t2',253);ne('t1','t2','prepare_no')
 a.label('counter_passive');readabs('t1',0x80134018);ne('t1','zero','prepare_no');readabs('t1',0x8013401c);ne('t1','zero','prepare_no')
 a.label('command_ok')
 readabs('t1',0x80133fbc,1);ld('t2',92,'s1');ne('t1','t2','prepare_no')
 readabs('t1',0x80133fbd,1);ld('t2',84,'s1');ne('t1','t2','prepare_no')
 ld('t3',88,'s1');a.i(11,'t4','t3',2,'sltiu');eq('t4','zero','prepare_no');ld('t4',80,'s1');eq('t4','zero','issuer_command_ok')
 constcheck('t3',1,'prepare_no');a.li('t5',2);eq('t4','t5','issuer_dodge');constcheck('t4',3,'prepare_no');constcheck('t1',252,'prepare_no');jump('issuer_command_ok')
 a.label('issuer_dodge');constcheck('t1',253,'prepare_no');a.label('issuer_command_ok')
 diag(0xBC);readabs('s2',0x80133c38);constcheck('s2',0x8019a218,'prepare_no')
 readabs('s3',0x80133c44);constcheck('s3',0x8019ac28,'prepare_no')
 for side in range(2):
  readabs('t1',0x80133f0c+1-side,1);a.i(11,'t2','t1',74,'sltiu');eq('t2','zero','prepare_no');st('t1',REQUEST+side*12,'s0',2);st('zero',REQUEST+side*12+6,'s0',2)
  a.shift(0,'t1','t1',4,'sll');a.rr(33,'t0','s2','t1','addu')
  ld('t1',0,'t0',1);a.li('t2',255);eq('t1','t2','prepare_no');ld('t1',8,'t0',1);ne('t1','t2','prepare_no')
  ld('t1',4,'t0');a.li('t2',0x10000004);a.rr(36,'t1','t1','t2','and');ne('t1','zero','prepare_no')
  ld('t1',2,'t0',1);a.i(11,'t2','t1',74,'sltiu');eq('t2','zero','prepare_no');a.shift(0,'t2','t1',5,'sll');a.shift(0,'t1','t1',1,'sll');a.rr(35,'t2','t2','t1','subu');a.rr(33,'t0','s3','t2','addu')
  st('t0',REQUEST+side*12+8,'s0');ld('t1',22,'t0',2);eq('t1','zero','prepare_no');st('t1',REQUEST+side*12+4,'s0',2)
  readabs('t2',0x80134020-side*8+2,2);readabs('t3',0x80134020-side*8+4,2);ne('t2','t3','prepare_no');st('t2',REQUEST+side*12+2,'s0',2)
 ld('t1',REQUEST,'s0',2);ld('t2',REQUEST+12,'s0',2);eq('t1','t2','prepare_no');ld('t1',REQUEST+8,'s0');ld('t2',REQUEST+20,'s0');eq('t1','t2','prepare_no')
 diag(0xBD);a.li('s4',0);a.li('s2',0) # s2=ordinary primary lethal suppresses counter impact
 for side in range(2):
  readabs('t1',0x80134020-side*8,2);ld('t2',REQUEST+side*12+2,'s0',2);ld('t3',REQUEST+side*12+4,'s0',2)
  if side==0:
   ld('t4',4189,'s0',1);a.li('t5',252);eq('t4','t5','guard_mode');a.li('t5',253);ne('t4','t5','mode_ready')
   a.i(12,'t4','t1',0x30,'andi');a.li('t5',0x30);ne('t4','t5','prepare_no');a.i(14,'t1','t1',0x30,'xori');jump('mode_ready')
   a.label('guard_mode');a.i(12,'t4','t1',0x30,'andi');a.li('t5',0x20);ne('t4','t5','prepare_no');a.i(14,'t1','t1',0x20,'xori');a.label('mode_ready')
  for flag in (0,1):a.li('t4',flag);eq('t1','t4',f'miss{side}')
  for flag in (2,3,6,7):a.li('t4',flag);eq('t1','t4',f'hit{side}')
  for flag in (10,11,14,15):a.li('t4',flag);eq('t1','t4',f'lethal{side}')
  jump('prepare_no');a.label(f'miss{side}');ne('t2','zero','prepare_no')
  if side==1:
   ne('s2','zero','class_done1')
   ld('t4',4189,'s0',1);a.i(11,'t4','t4',251,'sltiu');eq('t4','zero','class_done1')
  a.li('t4',1);st('t4',REQUEST+side*12+6,'s0',2);a.i(13,'s4','s4',1<<side,'ori');jump(f'class_done{side}')
  a.label(f'hit{side}')
  if side==1:
   eq('s2','zero','counter_live');a.rr(43,'t4','t3','t2','sltu');ne('t4','zero','prepare_no');jump('class_done1');a.label('counter_live')
  a.rr(43,'t4','t2','t3','sltu');eq('t4','zero','prepare_no');a.i(13,'s4','s4',1<<side,'ori');jump(f'class_done{side}')
  a.label(f'lethal{side}')
  if side==1:ne('s2','zero','prepare_no')
  ne('t2','t3','prepare_no');a.i(13,'s4','s4',1<<side,'ori')
  if side==0:a.li('s2',1)
  a.label(f'class_done{side}')
 st('s4',REQUEST+24,'s0');st('zero',REQUEST+28,'s0');st('s5',REQUEST+32,'s0');ld('t1',4,'s5');st('t1',REQUEST+36,'s0');a.li('t1',payload_base);st('t1',REQUEST+40,'s0')
 copy(state_base+RESULTS,0x80134018,16)
 a.add('a0','s0',HEADER);a.mov('a1','s5');a.li('a2',76);call('copy')
 a.add('a0','s5',76);a.add('a1','s0',REQUEST);a.li('a2',REQUEST_BYTES);call('copy')
 diag(0x31);st('zero',PHASE,'s0');a.li('v0',1);jump('prepare_return')
 a.label('prepare_no');diag(0xFFFF);a.li('v0',0)
 a.label('prepare_return')
 for i,r in enumerate(['s0','s1','s2','s3','s4','s5','ra']):ld(r,16+4*i,'sp')
 a.add('sp','sp',48);a.jr('ra');a.nop()
 # Background builder callback at6A92C, after original yield, before row0.
 # Wrapper must only call while this bank/state generation is resident.
 a.label('window_template');a.add('sp','sp',-64)
 regs=['v0','v1','a0','a1','a2','a3','t0','t1','t2','t3','t4','t5','t6','t7','t8','t9']
 for i,r in enumerate(regs):st(r,4*i,'sp')
 a.li('t0',state_base);ld('t1',PHASE,'t0');a.li('t2',7);ne('t1','t2','window_return');ld('t1',28,'t0');eq('t1','zero','window_return');ne('s5','zero','window_return') # s5 is original row index21
 a.i(11,'t2','s6',2,'sltiu');eq('t2','zero','window_return') # s6=window22
 readabs('t2',0x80133f70);a.i(11,'t3','t2',2,'sltiu');eq('t3','zero','window_return')
 a.shift(0,'t3','s6',1,'sll');a.rr(33,'t3','t3','t2','addu');a.li('t4',1);a.emit(m.R['t3']<<21|m.R['t4']<<16|m.R['t4']<<11|4,'sllv t4,t4,t3');a.rr(36,'t5','t1','t4','and');eq('t5','zero','window_return')
 a.shift(0,'t3','t3',2,'sll');a.li('t5',0x8011a438);a.rr(33,'t5','t5','t3','addu');ld('t5',0,'t5');ne('t5','s2','window_return') # s2 original packet pointer18
 # Verify current pointer equals its fixed known table entry, not arbitrary RAM.
 a.li('t6',0x80182f1c);a.li('t7',0);eq('t3','t7','window_pointer_check');a.li('t6',0x8017e91c);a.li('t7',4);eq('t3','t7','window_pointer_check');a.li('t6',0x8018ce1c);a.li('t7',8);eq('t3','t7','window_pointer_check');a.li('t6',0x8018881c)
 a.label('window_pointer_check');ne('t5','t6','window_return');a.li('t7',0);a.mov('t8','t5')
 a.label('window_row');a.li('t6',0)
 a.label('window_col');a.li('t9',3);st('t9',3,'t8',1);a.li('t9',0x75);st('t9',7,'t8',1);st('t6',8,'t8',2);st('t7',10,'t8',2);a.add('t8','t8',16);a.add('t6','t6',8);a.li('t9',320);ne('t6','t9','window_col');a.add('t7','t7',8);a.li('t9',224);ne('t7','t9','window_row')
 a.li('t0',state_base);ld('t1',28,'t0');a.rr(38,'t1','t1','t4','xor');st('t1',28,'t0')
 a.label('window_return')
 for i,r in enumerate(regs):ld(r,4*i,'sp')
 a.add('sp','sp',64);a.mov('s3','zero');a.shift(0,'v0','fp',2,'sll');a.jr('ra');a.nop()
 a.label('normalize_f_metadata')
 for off in range(2,157,14):setabs(0x8018ee02+off,13,2)
 for off in (420,452,484):setabs(0x8018d4dc+off,0xffff,2)
 for off in (420,452,484):setabs(0x8019e000+off,0xffff,2)
 a.jr('ra');a.nop()
 a.label('miss_script')
 for off in range(0,len(MISS_SCRIPT),4):a.emit(int.from_bytes(MISS_SCRIPT[off:off+4],'little'),'.word authored MISS script')
 a.label('miss_script_end');a.label('miss_descriptors')
 desc=miss_descriptors()
 for off in range(0,len(desc),4):a.emit(int.from_bytes(desc[off:off+4],'little'),'.word authored MISS descriptors')
 a.label('global_spans')
 for addr,n in LEASED:a.emit(addr,'.word global address');a.emit(n,'.word global size')
 code=a.finish()
 spans=[(code_base,len(code)),(state_base,STATE_BYTES),(payload_base,838),(GPU_BACKUP[0],GPU_BYTES)]
 for i,(start,size) in enumerate(spans):
  if not (0x80200000<=start<start+size<=0x80800000):raise ValueError('8MiB expansion owner range')
  for old_start,old_size in spans[:i]:
   if start<old_start+old_size and old_start<start+size:raise ValueError('code/state/payload overlap')
 if code_base != CODE_BASE or len(code)>12288 or state_base != STATE_BASE:raise ValueError('Reserved EX code/state bounds')
 return {'code':code,'rows':a.rows,'entries':a.labels,'state_bytes':STATE_BYTES,'request_bytes':REQUEST_BYTES,
         'window_hook':{'site':0x8006a92c,'before':(0x00009821,0x001e1080),'resume':0x8006a934,'entry':a.labels['window_template']},'validators':{'bank_valid':bank_valid,'roots_valid':roots_valid},'normal_lethal_supported':True,'zero_damage_extra_sound':False,'native_execution':False,'unresolved':['native renderer and original descendant runtime unverified','special/recovery/alternative recipients fail closed']}
if __name__=='__main__':
 raise SystemExit('Use emit(bank_valid=..., roots_valid=...) with reviewed capture entries; no default validator bypass')
