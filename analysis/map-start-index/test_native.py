"""Emitted EX adapters plus original loader continuations; synthetic metadata.
Uses local authenticated BOOT solely as private test input, never writes assets.
"""
from pathlib import Path
from collections import defaultdict
import hashlib,struct
import native_cache as n, mips_model as m
ROOT=Path(__file__).resolve().parents[2]
boot=Path(__import__('os').environ.get('SRWEX_BOOT', str(ROOT/'private/original-identity/BOOT.bin'))).read_bytes()
assert hashlib.sha256(boot).hexdigest()=='9cdc5cd2a63540d62a8f9c2edaa837eea6e06fb30580777a989f393f1e106f7b'
x=n.emit();END=0x8ffffff0;code=m.words(x['code'],n.BASE)
for pc,old,new in x['patches']:assert struct.unpack_from('<I',boot,pc-0x80010000+2048)[0]==old
for lo,hi in [(0x800522F0,0x800523F8),(0x800520A8,0x80052200)]:code.update(m.words(boot[lo-0x80010000+2048:hi-0x80010000+2048],lo))
code.update({0x80051844:0x24020000,0x80051848:0x03e00008,0x8005184c:0})
q=m.Machine(code,n.BASE,[0]*32);q.memory=defaultdict(int)
def run(label,stop=END):
 q.pc=x['entries'][label] if isinstance(label,str) else label;q.next_pc=q.pc+4;q.pending_load=None
 lim=20000
 while q.pc!=stop and lim:q.step();lim-=1
 assert lim,hex(q.pc)
 assert not q.load_hazards,q.load_hazards

def seed(depth=2):
 q.memory=defaultdict(int);q.r=[i*0x10101 for i in range(32)];q.r[0]=0;q.r[29]=0x801ff000;q.r[31]=END
 q.put(0x800105f8,0x800105fc);q.put(n.VM_DEPTH,depth)
 for i in range(15):q.put(n.VM_PREFIX+4*i,0x80011000+16*i)
 q.put(n.DIR_ORIGIN,n.ORIGIN&65535,2);q.put(n.DIR_ORIGIN+2,n.ORIGIN>>16,2);q.put(n.DIR_LENGTH,n.FILE_LENGTH)
 q.put(n.INDEX_SLOT,0xffffffff)
 for i,v in enumerate(sum((list(p) for p in n.PAIRS),[])):q.put(0x801c0598+4*i,v)
 q.put(n.START,0x80,1);q.put(n.END,0x81,1)

def start():
 q.r[2]=n.START;before=q.r.copy();run('vm_fetch',0x80062e38)
 before[2]+=1;before[3]=0x80;assert q.r==before

def fill(result=0):
 q.r[2]=result&0xffffffff;q.r[21]=17;q.r[18]=189;q.r[19]=0xffffffff;q.r[20]=3;q.r[22]=3;q.r[23]=0x801c0000
 q.put(n.VM,0x80010bdc);before=q.r.copy();run('header',0x80051b38 if result==-1 else 0x80051c68)
 before[2]=189<<3;assert q.r==before

def lookup(kind,index,*,baseline=False):
 q.put(n.VM,0x80010bdf+12*(index-179));q.r[3]=n.INDEX_SLOT
 q.r[4]=17;q.r[6]=index if kind=='sync' else 3;q.r[8]=0xffffffff
 q.r[9]=3;q.r[10]=0x80148c60;q.r[11]=0xffffffff;q.r[12]=0x801d0000;q.r[13]=0x801e0000
 q.r[16]=0xffffffff;q.r[17]=17;q.r[20]=index
 if baseline:
  q.r[2]=0xffffffff;q.r[8 if kind=='sync' else 16]=0x801c0000
 else:
  before=q.r.copy();run(kind,0x800522f0 if kind=='sync' else 0x800520a8)
  before[2]=0xffffffff;before[8 if kind=='sync' else 16]=n.PAIRS_BASE-179*8
  assert q.r==before
 q.put(0x80148c6c,0x1234)
 run(0x800522f0 if kind=='sync' else 0x800520a8,0x800523e4 if kind=='sync' else 0x800521f8)
 return (q.r[4:8],q.get(q.r[29]+16),q.get(q.r[29]+20),q.get(q.r[29]+24)) if kind=='sync' else tuple(q.r[16:20])

for depth in (0,2,15):
 seed(depth);start();assert q.get(n.STATE)==1;fill();assert q.get(n.STATE+8)==1
 for kind in ('sync','async'):
  for i in (179,180,181):
   # Original low-RAM index vs high-RAM owned24B gives same payload dispatch.
   savedmem=dict(q.memory);savedregs=q.r.copy();baseline=lookup(kind,i,baseline=True)
   q.memory=defaultdict(int,savedmem);q.r=savedregs;cached=lookup(kind,i)
   assert baseline==cached,(kind,i,baseline,cached)
 assert q.get(n.INDEX_SLOT)==0xffffffff
 q.r[2]=n.END;run('vm_fetch',0x80062e38);assert q.get(n.STATE)==q.get(n.STATE+8)==0
seed();start();fill(-1);assert q.get(n.STATE+8)==0
for kind in ('pairs','filelength','origin','prefix','slot','depth','operand'):
 seed();start()
 if kind=='pairs':q.put(0x801c0598,1)
 if kind=='filelength':q.put(n.DIR_LENGTH,1)
 if kind=='origin':q.put(n.DIR_ORIGIN,0,2)
 if kind=='prefix':q.put(n.VM_PREFIX,1)
 if kind=='slot':q.put(n.INDEX_SLOT,0)
 if kind=='depth':q.put(n.VM_DEPTH,1)
 if kind=='operand':
  q.r[2]=0;q.r[21]=17;q.r[18]=189;q.r[19]=0xffffffff;q.r[20]=3;q.r[22]=3;q.r[23]=0x801c0000;q.put(n.VM,0x80010bdb);run('header',0x80051c68)
 else:fill()
 assert q.get(n.STATE+8)==0 and q.get(n.STATE)==0
seed(16);start();assert q.get(n.STATE)==0
seed();q.put(n.STATE+4,0xffffffff);start();assert q.get(n.STATE)==0 and q.get(n.STATE+4)==0xffffffff
seed();start();fill();q.r[31]=END;run('invalidate');assert q.get(n.STATE)==q.get(n.STATE+8)==0 and q.get(n.STATE+4)==1
start();fill();assert q.get(n.STATE+4)==2
print('PASS EX emitted ABI/load-delay, original success/failure branch, 18 original payload-dispatch differential cases, ownership/identity rejection, generation/end/root invalidation; no emulator run')
# Unsupported requests keep the original local pointer and original global slot.
for label,mode,index,ptr in [('sync',18,179,0xffffffff),('async',17,178,0xffffffff),('sync',0x2011,179,0xffffffff),('async',17,179,0x801d0000)]:
 seed();start();fill();q.r[3]=n.INDEX_SLOT;q.put(n.INDEX_SLOT,ptr);q.put(n.VM,0x80010bdf)
 q.r[4]=mode;q.r[6]=index;q.r[17]=mode;q.r[20]=index;before=q.r.copy()
 run(label,0x800522f0 if label=='sync' else 0x800520a8)
 before[2]=0xffffffff;before[8 if label=='sync' else 16]=ptr;assert q.r==before and q.get(n.INDEX_SLOT)==ptr
# Existing receipt cannot survive reset or corrupted owned index words.
for reason in ('reset','owned_pair','prefix','identity'):
 seed();start();fill();q.put(n.VM,0x80010bdf);q.r[3]=n.INDEX_SLOT;q.r[4]=17;q.r[6]=179
 if reason=='reset':q.r[31]=END;run('invalidate')
 if reason=='owned_pair':q.put(n.PAIRS_BASE,0)
 if reason=='prefix':q.put(n.VM_PREFIX,0x80012000)
 if reason=='identity':q.put(n.DIR_LENGTH,1)
 run('sync',0x800522f0);assert q.r[8]==0xffffffff and q.get(n.STATE+8)==0
print('PASS 8 additional unsupported-pointer/flags and post-publication rejection cases')
