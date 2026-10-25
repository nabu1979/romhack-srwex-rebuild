"""Unwired EX MIPS capture candidate. No binary/media reader or asset payload.
Runtime full-bank CRC32 and exact critical words gate each natural capture.
Expected constants must come from caller-verified input SHA and target recipe. 'captured' is not display-layout readiness.
"""
from pathlib import Path
import importlib.util, zlib, struct
p=Path(__file__).resolve().parents[1]/'music-cache/assembler.py'
s=importlib.util.spec_from_file_location('ex_owned_capture_assembler',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
CODE=0x80205000;STATE=0x80219000;PAYLOAD=0x80219100
EPOCH=0;AUTH=4;CAPTURED=8;ARMED=12;SUCCESS=16;COUNT=20;LATCH=24;OPERAND=28;CAPTURE_EPOCH=32;BASE=36;CANDIDATE=40;RENDER_BASE=44;RENDER_EPOCH=48;STATE_BYTES=52
SCRIPT_COPY=0x80250000;SCRIPT_LIMIT=0x80260000
ORIGINAL=0x8009F068;RAW=0x801002A4;SYNC=0x800FE7C4;VM=0x80133E88

BANK=0x801C0000  # Legacy test fixture base only; never a runtime assumption.
PAYLOAD_BYTES=838
BANK_BYTES=53826
LOW_RAM_START=0x80010000;LOW_RAM_END=0x80200000
CRITICAL_RANGES=((0,0x24),(0x528,0x544),(0x133A,0x133A+182),(0x15B1,0x15B1+162),(0x16BF,0x16BF+18))
CRITICAL_OFFSETS=tuple(sorted({off for lo,hi in CRITICAL_RANGES for off in range(lo&~3,(hi+3)&~3,4)}))

def reference_spec(map_eff):
 if len(map_eff) not in (BANK_BYTES,BANK_BYTES+33):raise ValueError('EX MAP_EFF length')
 # Caller authenticates original input SHA and exact title recipe before this.
 offsets=CRITICAL_OFFSETS
 return {'bank_bytes':len(map_eff),'bank_crc32':zlib.crc32(map_eff)&0xffffffff,
         'critical_words':[(off,struct.unpack_from('<I',map_eff,off)[0]) for off in offsets]}

def emit(bank_crc32, critical_words, bank_bytes=BANK_BYTES, *, diagnostics=False):
 if bank_bytes not in (BANK_BYTES,BANK_BYTES+33):raise ValueError('EX MAP_EFF allowed length')
 if not SCRIPT_COPY+bank_bytes<=SCRIPT_LIMIT:raise ValueError('Private script snapshot reservation')
 if not isinstance(bank_crc32,int) or not 0<=bank_crc32<=0xffffffff:raise ValueError('CRC32')
 critical_words=list(critical_words)
 if tuple(sorted(o for o,v in critical_words))!=CRITICAL_OFFSETS:raise ValueError('Complete critical ranges required')
 critical_words.sort()
 for o,v in critical_words:
  if o%4 or not 0<=o<=BANK_BYTES-4 or not 0<=v<=0xffffffff:raise ValueError('Critical range')
 a=m.Assembler(CODE)
 dp=Path(__file__).resolve().parents[1]/"battle-skip/metadata_diagnostics.py"
 ds=importlib.util.spec_from_file_location("ex_capture_metadata_diagnostics",dp);dm=importlib.util.module_from_spec(ds);ds.loader.exec_module(dm)
 def ld(r,o=0,b='s0',w=4):a.i({1:36,2:37,4:35}[w],r,b,o,'load');a.nop()
 def st(r,o=0,b='s0',w=4):a.i({1:40,2:41,4:43}[w],r,b,o,'store')
 def ne(x,y,l):a.b(5,x,y,l);a.nop()
 def eq(x,y,l):a.b(4,x,y,l);a.nop()
 def jump(l):a.j(l);a.nop()
 def call(l):a.j(l,True);a.nop()
 def prologue():
  a.add('sp','sp',-48)
  for i,r in enumerate(['s0','s1','s2','s3','ra']):st(r,16+4*i,'sp')
  a.li('s0',STATE)
 def epilogue():
  for i,r in enumerate(['s0','s1','s2','s3','ra']):ld(r,16+4*i,'sp')
  a.add('sp','sp',48);a.jr('ra');a.nop()
 def check(r,value,label):a.li('t9',value);ne(r,'t9',label)
 a.label('cold_init');a.li('t0',STATE)
 for off in range(0,STATE_BYTES,4):st('zero',off,'t0')
 a.jr('ra');a.nop()
 a.label('invalidate');a.li('t0',STATE)
 for off in range(4,STATE_BYTES,4):st('zero',off,'t0')
 a.jr('ra');a.nop()
 a.label('handler');prologue()
 # The same native handler also restores the image (1D/01). Those calls
 # must not erase a capture receipt. Reject unreadable VM pointers first.
 a.li('t0',VM);ld('s2',0,'t0')
 a.li('t8',LOW_RAM_START);a.rr(43,'t0','s2','t8','sltu');ne('t0','zero','original_passthrough')
 a.li('t8',LOW_RAM_END-2);a.rr(43,'t0','t8','s2','sltu');ne('t0','zero','original_passthrough')
 ld('t0',0,'s2',1);check('t0',0x1d,'original_passthrough')
 ld('t0',1,'s2',1);ne('t0','zero','original_passthrough')
 for off in [AUTH,CAPTURED,ARMED,SUCCESS,COUNT,CAPTURE_EPOCH,BASE,CANDIDATE,RENDER_BASE,RENDER_EPOCH]:st('zero',off)
 a.li('t0',VM);ld('s2',0,'t0')
 a.add('t7','s2',-0xF);st('t7',CANDIDATE);call('candidate_valid');ne('v0','zero','base_found')
 a.add('t7','s2',-0x534);st('t7',CANDIDATE);call('candidate_valid');eq('v0','zero','original_only')
 a.label('base_found');ld('t7',CANDIDATE);st('t7',BASE);st('zero',CANDIDATE)
 a.li('t0',0x80122758);ld('t0',0,'t0');check('t0',0x80122718,'original_only');a.li('t0',0x80122734);ld('t0',0,'t0');a.addr('t9','raw_observer');ne('t0','t9','original_only');ld('s1',EPOCH);a.li('t0',0xffffffff);eq('s1','t0','original_only')
 a.label('operand_ok');ld('t0',0,'s2',1);check('t0',0x1d,'original_only');ld('t0',1,'s2',1);ne('t0','zero','original_only')
 a.add('s1','s1',1);st('s1',EPOCH);st('s1',LATCH);st('s2',OPERAND);a.li('t0',1);st('t0',AUTH);st('t0',ARMED)
 dm.event(a,1,diagnostics)
 call(ORIGINAL);st('v0',36,'sp');st('v1',40,'sp');check('v0',0xD002,'finish')
 a.li('a0',0);call(SYNC);ne('v0','zero','finish');call('source_bank_valid');eq('v0','zero','finish')
 ld('t0',EPOCH);ne('t0','s1','finish');ld('t0',AUTH);check('t0',1,'finish');ld('t0',ARMED);check('t0',1,'finish')
 a.li('t0',VM);ld('t0',0,'t0');ne('t0','s2','finish');ld('t0',SUCCESS);check('t0',1,'finish');ld('t0',COUNT);check('t0',1,'finish')
 # Same-epoch natural HP metadata belongs to descriptor bank3, not bank0.
 # Exact table pointers and registered extents are authenticated before copying.
 for addr,value,width in [(0x8014B27C,0x8018E41C,4),(0x8014B280,0x8018D41C,4),(0x8014B2C0,0,2),(0x8014B340,96,2)]:
  a.li('t0',addr);ld('t1',0,'t0',width);check('t1',value,'finish')
 for totaladdr,capaddr,countaddr,minimum,maxcap,start in [(0x8014B298,0x8014B266,0x8014B300,198,512,0),(0x8014B29A,0x8014B268,0x8014B380,272,2048,96)]:
  a.li('t0',totaladdr);ld('t1',0,'t0',2);a.li('t0',capaddr);ld('t2',0,'t0',2);a.li('t0',countaddr);ld('t3',0,'t0',2)
  a.i(11,'t4','t3',minimum,'sltiu');ne('t4','zero','finish')
  a.add('t3','t3',start);a.rr(43,'t4','t1','t3','sltu');ne('t4','zero','finish')
  a.rr(43,'t4','t2','t1','sltu');ne('t4','zero','finish');a.li('t4',maxcap);a.rr(43,'t4','t4','t2','sltu');ne('t4','zero','finish')
 a.li('t0',0x8018EE02);a.li('t1',PAYLOAD);a.li('t2',238);call('copy')
 a.li('t0',0x8018D4DC);a.li('t1',PAYLOAD+238);a.li('t2',544);call('copy')
 a.li('t0',0x8018E42A);a.li('t1',PAYLOAD+782);a.li('t2',56);call('copy')
 # Only the independently proven singleton closure is admitted; future chains
 # remain original-animation fallback rather than following unowned rows.
 for label,offset,count in [('digits',0,17),('zero',782,4)]:
  a.li('t0',PAYLOAD+offset+12);a.li('t1',count);a.label('chain_'+label)
  ld('t2',0,'t0',2);ne('t2','zero','finish');a.add('t0','t0',14);a.add('t1','t1',-1);ne('t1','zero','chain_'+label)

 # Preserve only authenticated CPU script bytes; original staging RAM remains reusable.
 ld('t0',BASE);a.li('t1',SCRIPT_COPY);a.li('t2',bank_bytes);call('copy')
 call('source_bank_valid');eq('v0','zero','finish')
 call('snapshot_valid');eq('v0','zero','finish')
 # A later invalidation can never leave this same-epoch payload admitted.
 ld('t0',EPOCH);ne('t0','s1','finish');ld('t0',AUTH);check('t0',1,'finish');st('s1',CAPTURE_EPOCH);st('s1',RENDER_EPOCH);a.li('t0',SCRIPT_COPY);st('t0',RENDER_BASE);a.li('t0',1);st('t0',CAPTURED)
 a.label('finish');dm.event(a,2,diagnostics);st('zero',ARMED);ld('v0',36,'sp');ld('v1',40,'sp');epilogue()
 a.label('original_only');st('zero',BASE);st('zero',CANDIDATE)
 a.label('original_passthrough');call(ORIGINAL);epilogue()
 a.label('raw_observer');prologue();a.li('s3',0)
 ld('t0',ARMED);check('t0',1,'raw_call');ld('s1',LATCH);ld('t0',EPOCH);ne('s1','t0','raw_call');check('a1',0x8018701C,'raw_call')
 for off,val in [(0,832),(2,0),(4,86),(6,256)]:ld('t0',off,'a0',2);check('t0',val,'raw_call')
 a.li('s3',1)
 a.label('raw_call');call(RAW);st('v0',36,'sp');st('v1',40,'sp');eq('s3','zero','raw_return')
 ld('t0',ARMED);check('t0',1,'raw_return');ld('t0',EPOCH);ne('t0','s1','raw_return');ld('t0',COUNT)
 # Saturate at two. Multiple matched transfers cannot publish a payload.
 a.li('t1',2);eq('t0','t1','raw_return');a.add('t0','t0',1);st('t0',COUNT);st('zero',SUCCESS)
 ne('v0','zero','raw_return');a.li('t0',1);st('t0',SUCCESS)
 a.label('raw_return');ld('v0',36,'sp');ld('v1',40,'sp');epilogue()
 a.label('copy');ld('t3',0,'t0',1);st('t3',0,'t1',1);a.add('t0','t0',1);a.add('t1','t1',1);a.add('t2','t2',-1);ne('t2','zero','copy');a.jr('ra');a.nop()
 # Exact critical script words, generated privately from the verified target.
 # Public validators only read the fully authenticated base. Candidate base
 # is private to discovery, and is erased before any original handler call.
 a.label('render_context');a.li('t0',STATE)
 for off in (AUTH,CAPTURED):ld('t1',off,'t0');check('t1',1,'roots_no')
 ld('t1',EPOCH,'t0');eq('t1','zero','roots_no')
 for off in (CAPTURE_EPOCH,RENDER_EPOCH):ld('t2',off,'t0');ne('t1','t2','roots_no')
 ld('t7',RENDER_BASE,'t0');check('t7',SCRIPT_COPY,'roots_no');a.li('v0',1);a.jr('ra');a.nop()
 a.label('roots_valid');a.add('sp','sp',-24);st('ra',16,'sp');call('render_context');eq('v0','zero','roots_public_ret');call('roots_compare')
 a.label('roots_public_ret');ld('ra',16,'sp');a.add('sp','sp',24);a.jr('ra');a.nop()
 a.label('roots_at');a.i(12,'t0','t7',3,'andi');ne('t0','zero','roots_no')
 a.li('t8',LOW_RAM_START);a.rr(43,'t0','t7','t8','sltu');ne('t0','zero','roots_no')
 a.li('t8',LOW_RAM_END-bank_bytes);a.rr(43,'t0','t8','t7','sltu');ne('t0','zero','roots_no')
 a.label('roots_compare');a.addr('t0','critical_table');a.mov('t4','t7');a.li('t5',0xffffffff)
 a.label('root_loop');ld('t1',0,'t0');eq('t1','t5','roots_yes');ld('t2',4,'t0');a.rr(33,'t3','t4','t1','addu');ld('t3',0,'t3');ne('t2','t3','roots_no');a.add('t0','t0',8);jump('root_loop')
 a.label('roots_yes');a.li('v0',1);a.jr('ra');a.nop()
 a.label('roots_no');a.li('v0',0);a.jr('ra');a.nop()
 a.label('bank_valid');a.add('sp','sp',-24);st('ra',16,'sp');call('render_context');eq('v0','zero','bank_ret');call('roots_compare');eq('v0','zero','bank_ret');jump('bank_crc')
 a.label('snapshot_valid');a.li('t7',SCRIPT_COPY);a.add('sp','sp',-24);st('ra',16,'sp');call('roots_compare');eq('v0','zero','bank_ret');jump('bank_crc')
 a.label('source_bank_valid');a.li('t0',STATE);ld('t7',BASE,'t0');jump('bank_at')
 a.label('candidate_valid');a.li('t0',STATE);ld('t7',CANDIDATE,'t0')
 a.label('bank_at');a.add('sp','sp',-24);st('ra',16,'sp');call('roots_at');eq('v0','zero','bank_ret')
 a.label('bank_crc');a.mov('t0','t7');a.li('t1',bank_bytes);a.li('t2',0xffffffff);a.li('t6',0xedb88320)
 a.label('crc_byte');ld('t3',0,'t0',1);a.rr(38,'t2','t2','t3','xor');a.li('t4',8)
 a.label('crc_bit');a.i(12,'t5','t2',1,'andi');a.shift(2,'t2','t2',1,'srl');eq('t5','zero','crc_next');a.rr(38,'t2','t2','t6','xor')
 a.label('crc_next');a.add('t4','t4',-1);ne('t4','zero','crc_bit');a.add('t0','t0',1);a.add('t1','t1',-1);ne('t1','zero','crc_byte')
 a.rr(39,'t2','t2','zero','nor');a.li('t3',bank_crc32);a.li('v0',0);ne('t2','t3','bank_ret');a.li('v0',1)
 a.label('bank_ret');ld('ra',16,'sp');a.add('sp','sp',24);a.jr('ra');a.nop()
 # Narrow original whole-file loader observation. Preserve every incoming
 # register except changes made by the two displaced original instructions.
 a.label('file_load');a.add('sp','sp',-16);st('t0',0,'sp');st('t1',4,'sp')
 a.i(12,'t0','a0',255,'andi');a.li('t1',22);ne('t0','t1','file_resume')
 a.li('t0',STATE)
 for off in range(4,STATE_BYTES,4):st('zero',off,'t0')
 a.label('file_resume');ld('t0',0,'sp');ld('t1',4,'sp');a.add('sp','sp',16)
 a.emit(0x27bdffd8,'original addiu sp,sp,-40');a.emit(0x00a05821,'original addu t3,a1,zero')
 a.j(0x80052294);a.nop()
 a.label('critical_table')
 for off,word in critical_words:a.emit(off,'.word offset');a.emit(word,'.word target')
 a.emit(0xffffffff,'.word end');a.emit(0,'.word padding')
 code=a.finish();assert len(code)<=4096
 return {'code':code,'entries':a.labels,'state':STATE,'state_bytes':STATE_BYTES,'authenticated_base_offset':BASE,'render_base_offset':RENDER_BASE,'render_epoch_offset':RENDER_EPOCH,'script_copy':SCRIPT_COPY,'script_bytes':bank_bytes,'payload':PAYLOAD,'bytes':len(code),'unwired':True,'bank_bytes':bank_bytes,'bank_crc32':bank_crc32,'critical_words':len(critical_words),
 'required_bindings':[(0x8011A86C,ORIGINAL,a.labels['handler']),(0x80122734,RAW,a.labels['raw_observer']),(0x8005228C,0x27bdffd8,0x08000000|((a.labels['file_load']>>2)&0x03ffffff)),(0x80052290,0x00a05821,0)]}
