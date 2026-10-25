"""Emitted capture MIPS with synthetic SDK/VM stubs; no game execution."""
import importlib.util
from pathlib import Path
from collections import defaultdict
import capture_component as c
p=Path(__file__).resolve().parents[1]/'music-cache/mips_model.py'
s=importlib.util.spec_from_file_location('capture_machine',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
bank=bytearray((i*19+7)&255 for i in range(c.BANK_BYTES))
for off in (0xF,0x534):bank[off:off+2]=bytes((0x1D,0))
x=c.emit(**c.reference_spec(bank));END=0x8ffffff0;RECT=0x801ff800

def stub(pc,return_value,calls=0):
 a=c.m.Assembler(pc);a.add('sp','sp',-24);a.sw('ra',16,'sp')
 for _ in range(calls):
  a.li('a0',RECT);a.li('a1',0x8018701C);a.j(x['entries']['raw_observer'],True);a.nop()
 a.li('v0',return_value);a.li('v1',0x12345678);a.lw('ra',16,'sp');a.nop();a.add('sp','sp',24);a.jr('ra');a.nop();return a.finish()

def case(calls=1,rawret=0,syncret=0,deferred=False,epoch=0,operand=0x801C000F,rect=(832,0,86,256),binding=True,epoch_change=False,bank_ok=True,base=c.BANK,metadata_bad=None):
 code=m.words(x['code'],c.CODE)
 for label in ('source_bank_valid','snapshot_valid'):
  code[x['entries'][label]]=0x08000000|((0x803f0000>>2)&0x3ffffff);code[x['entries'][label]+4]=0
 code.update(m.words(stub(0x803f0000,1 if bank_ok else 0),0x803f0000))
 code[x['entries']['candidate_valid']]=0x08000000|((0x803f0100>>2)&0x3ffffff);code[x['entries']['candidate_valid']+4]=0
 a=c.m.Assembler(0x803f0100);a.li('t0',c.STATE);a.lw('t1',c.CANDIDATE,'t0');a.nop();a.li('t2',base);a.li('v0',0);a.b(5,'t1','t2','out');a.nop();a.li('v0',1 if bank_ok else 0);a.label('out');a.jr('ra');a.nop();code.update(m.words(a.finish(),0x803f0100))
 code.update(m.words(stub(c.ORIGINAL,0xD002,0 if deferred else calls),c.ORIGINAL))
 code.update(m.words(stub(c.RAW,rawret),c.RAW))
 code.update(m.words(stub(c.SYNC,syncret,calls if deferred else 0),c.SYNC))
 q=m.Machine(code,x['entries']['handler'],[0]*32);q.memory=defaultdict(int)
 q.r[29]=0x801ff000;q.r[31]=END;q.r[16:24]=list(range(0x123400,0x123408));before=q.r[16:24].copy();q.r[28]=0x80133c00;q.r[4:8]=[0x123,0x234,0x345,0x456];incoming=q.r[4:8].copy()
 q.put(0x80122758,0x80122718);q.put(0x80122734,x['entries']['raw_observer'] if binding else c.RAW);q.put(c.STATE+c.EPOCH,epoch);q.put(c.STATE+c.AUTH,1);q.put(c.VM,operand)
 for i,v in enumerate(bank):q.put(base+i,v,1)
 q.put(operand,0x1d,1);q.put(operand+1,0,1)
 for i,v in enumerate(rect):q.put(RECT+2*i,v,2)
 expected=[]
 for payload_base,n in [(0x8018EE02,238),(0x8018D4DC,544),(0x8018E42A,56)]:
  b=bytearray((i*17+n)%256 for i in range(n))
  if n in (238,56):
   for j in range(n//14):b[j*14+12:j*14+14]=b"\0\0"
  expected.append(b)
  for i,v in enumerate(b):q.put(payload_base+i,v,1)
 for addr,value,width in [(0x8014B27C,0x8018E41C,4),(0x8014B280,0x8018D41C,4),(0x8014B2C0,0,2),(0x8014B340,96,2),(0x8014B298,199,2),(0x8014B266,512,2),(0x8014B300,199,2),(0x8014B29A,976,2),(0x8014B268,2048,2),(0x8014B380,272,2)]:q.put(addr,value,width)
 if metadata_bad:q.put(*metadata_bad)
 limit=600000
 while q.pc!=END and limit:
  if q.pc==c.ORIGINAL:assert q.r[4:8]==incoming
  if q.pc==x['entries']['snapshot_valid']:assert q.get(c.STATE+c.CAPTURED)==0 and q.get(c.STATE+c.RENDER_BASE)==0
  if epoch_change and q.pc==c.SYNC:q.put(c.STATE+c.EPOCH,epoch+2)
  q.step();limit-=1
 assert limit and not q.load_hazards,q.load_hazards
 assert q.r[16:24]==before and q.r[29]==0x801ff000 and q.r[28]==0x80133c00
 assert q.r[2]==0xD002 and q.r[3]==0x12345678
 assert q.get(c.STATE+c.ARMED)==0
 yes=(calls==1 and rawret==0 and syncret==0 and epoch<0xffffffff and operand in(base+0xF,base+0x534) and rect==(832,0,86,256) and binding and not epoch_change and bank_ok and metadata_bad is None)
 assert bool(q.get(c.STATE+c.CAPTURED))==yes,(calls,rawret,syncret,deferred,yes,[q.get(c.STATE+i) for i in range(0,44,4)]) 
 if yes:
  assert bytes(q.get(c.PAYLOAD+i,1) for i in range(c.PAYLOAD_BYTES))==b''.join(expected)
  assert q.get(c.STATE+c.BASE)==base and q.get(c.STATE+c.CANDIDATE)==0
  assert q.get(c.STATE+c.RENDER_BASE)==c.SCRIPT_COPY and q.get(c.STATE+c.RENDER_EPOCH)==epoch+1
  assert sum(pc==x['entries']['source_bank_valid'] for pc in q.executed)==2
  assert sum(pc==x['entries']['snapshot_valid'] for pc in q.executed)==1
  assert bytes(q.get(c.SCRIPT_COPY+i,1) for i in range(len(bank)))==bytes(q.get(base+i,1) for i in range(len(bank)))
 assert sum(1 for pc in q.executed if pc==c.ORIGINAL)==1
 return q
for deferred in (False,True):
 for calls in (0,1,2):
  for rawret in (0,-1):
   for syncret in (0,-1):case(calls,rawret,syncret,deferred)
case(epoch=0xffffffff);case(operand=0x801C0534);case(operand=0x801C0010);case(rect=(832,0,85,256))
case(binding=False);case(epoch_change=True);case(bank_ok=False)
for base in (0x80080000,0x80140000):
 for off in (0xF,0x534):case(base=base,operand=base+off)
print('PASS 59 synthetic emitted-MIPS cases; immediate/deferred/rawfailure/fencefailure/duplicate/missing/ABI/load-delays. Unwired, no game execution.')

# Restore/other directions and invalid VM pointers preserve the existing receipt.
for operand,opcode,direction in ((0x80010c02,0x1d,1),(0x801c000f,0x1d,2),(0x801c000f,0x1c,0),(0,0x1d,0),(0x801fffff,0x1d,0),(0xa01c000f,0x1d,0)):
 code=m.words(x['code'],c.CODE);code.update(m.words(stub(c.ORIGINAL,0xD002),c.ORIGINAL))
 q=m.Machine(code,x['entries']['handler'],[0]*32);q.memory=defaultdict(int)
 q.r[29]=0x801ff000;q.r[31]=END;q.r[4:8]=[11,22,33,44];q.r[16:24]=list(range(100,108));before=q.r.copy()
 q.put(c.VM,operand);q.put(operand,opcode,1);q.put(operand+1,direction,1)
 receipt=[9,1,1,0,1,1,9,0x801c000f,9,0x801c0000,0,c.SCRIPT_COPY,9]
 for i,v in enumerate(receipt):q.put(c.STATE+4*i,v)
 n=1000
 while q.pc!=END and n:
  if q.pc==c.ORIGINAL:assert q.r[4:8]==before[4:8]
  q.step();n-=1
 assert n and not q.load_hazards
 assert [q.get(c.STATE+4*i) for i in range(len(receipt))]==receipt
 assert q.r[16:24]==before[16:24] and q.r[29]==before[29]
 assert q.r[2:4]==[0xD002,0x12345678]
 assert sum(pc==c.ORIGINAL for pc in q.executed)==1
print('PASS 6 restore/non-capture/invalid-pointer passthrough cases: receipt and ABI preserved')

# Execute real emitted CRC + exact critical words on full synthetic bank.
def bank_run(mut=None,base=c.BANK,stored_base=None,entry='source_bank_valid'):
 q=m.Machine(m.words(x['code'],c.CODE),x['entries'][entry],[0]*32);q.memory=defaultdict(int)
 q.r[29]=0x801ff000;q.r[31]=END
 q.put(c.STATE+c.BASE,base if stored_base is None else stored_base);q.r[15]=base if stored_base is None else stored_base
 for i,v in enumerate(x['code']):q.put(c.CODE+i,v,1)
 data=bytearray(bank)
 if mut is not None:data[mut]^=1
 for i,v in enumerate(data):q.put(base+i,v,1)
 limit=7000000
 while q.pc!=END and limit:q.step();limit-=1
 assert limit and not q.load_hazards
 return q.r[2]
assert bank_run()==1
assert bank_run(base=0x80080000)==1
for badbase in (0,0x8000fffc,0x80080001,0x80200000-c.BANK_BYTES+1,0xa01c0000,0xffffffff):
 assert bank_run(stored_base=badbase)==0
 assert bank_run(stored_base=badbase,entry='roots_at')==0
assert bank_run(0x133A)==0
assert bank_run(0x1000)==0
# Invalidate preserves counter; only cold_init resets it.
for entry,expected in [('invalidate',7),('cold_init',0)]:
 q=m.Machine(m.words(x['code'],c.CODE),x['entries'][entry],[0]*32);q.memory=defaultdict(int);q.r[31]=END
 for o in range(0,c.STATE_BYTES,4):q.put(c.STATE+o,7)
 while q.pc!=END:q.step()
 assert q.get(c.STATE)==expected and all(q.get(c.STATE+o)==0 for o in range(4,c.STATE_BYTES,4))
print('PASS real MIPS CRC32/full-bank mismatch, exact-root mismatch, and invalidate/cold-init generation separation')

# Original file-loader entry observer: every incoming register/stack argument
# preserved except exact displaced addiu sp,-40 and addu t3,a1.
for fid in (0,21,22,23,0x2016,0x8016,0x22):
 q=m.Machine(m.words(x['code'],c.CODE),x['entries']['file_load'],[i*0x010101 for i in range(32)]);q.memory=defaultdict(int)
 q.r[4]=fid;q.r[29]=0x801ff000;before=q.r.copy()
 for off in range(0,c.STATE_BYTES,4):q.put(c.STATE+off,7)
 for i in range(8):q.put(q.r[29]+16+4*i,0x12340000+i)
 n=200
 while q.pc!=0x80052294 and n:q.step();n-=1
 assert n and not q.load_hazards
 expected=before.copy();expected[29]-=40;expected[11]=before[5]
 assert q.r==expected
 assert q.get(c.STATE)==7
 assert all(q.get(c.STATE+o)==(0 if fid&255==22 else 7) for o in range(4,c.STATE_BYTES,4))
 assert [q.get(before[29]+16+4*i) for i in range(8)]==[0x12340000+i for i in range(8)]
print('PASS 7 loader ID/flags/ABI/displaced/stack-argument cases; counter preserved')

# Only the reviewed 33-byte appended cut-in clone length is accepted.
for badlen in (53825,53827,53858,53860):
 try:c.reference_spec(bytes(badlen));raise AssertionError('accepted bad reference length')
 except ValueError:pass
 try:c.emit(0,c.reference_spec(bank)['critical_words'],bank_bytes=badlen);raise AssertionError('accepted bad emit length')
 except ValueError:pass
bank.extend(bytes((i*23)&255 for i in range(33)))
x=c.emit(**c.reference_spec(bank))
assert x['bank_bytes']==53859 and bank_run()==1 and bank_run(53858)==0
print('PASS allowed 53859-byte appended clone CRC, appended-byte corruption, other-length rejection')

# Registry/closure failures may never publish captured metadata.
for change in [(0x8014B27C,0,4),(0x8014B280,0,4),(0x8014B2C0,1,2),(0x8014B340,0,2),(0x8014B300,197,2),(0x8014B298,198,2),(0x8014B266,198,2),(0x8014B266,513,2),(0x8014B380,271,2),(0x8014B29A,367,2),(0x8014B268,975,2),(0x8014B268,2049,2),(0x8018EE02+12,1,2),(0x8018E42A+12,1,2)]:case(metadata_bad=change)
print('PASS 14 wrong metadata registry/capacity/closure rejection cases; 838-byte same-epoch payload')
