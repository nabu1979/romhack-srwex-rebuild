# SPDX-License-Identifier: MIT
"""Bounded EXMD v1 metadata summary; never emits raw descriptor/palette tables."""
import struct
BASE=0x220000
SLOT_SIZE=0x6000
SLOTS=(0x220100,0x226100,0x22c100,0x232100,0x238100)
EXMF=0x464d5845
EXMD=0x444d5845
ROOTS=tuple(range(1,5))+tuple(range(181,198))

def require(ok,why):
 if not ok:raise ValueError(why)
def u32(b,o):return struct.unpack_from('<I',b,o)[0]
def u16(b,o):return struct.unpack_from('<H',b,o)[0]
def lowram(p,n):return p%2==0 and 0x80000000<=p<=0x80200000-n

def closure(rows,count,start,total):
 if start==0xffff:return {'available':False,'reason':'bank3 absent'}
 if start+count>total:return {'available':False,'reason':'bank3 extent exceeds descriptor total'}
 result=[];all_rows=set()
 for root in ROOTS:
  seen=set();row=start+root;error=None
  if root>=count:error='root outside bank3 count'
  while error is None:
   if row>=total:error='chain outside descriptor total';break
   if row in seen:error='chain cycle';break
   seen.add(row);all_rows.add(row)
   delta=u16(rows,row*14+12)
   if delta==0:break
   if row+delta>0xffff:error='chain 16-bit overflow';break
   row+=delta
  result.append({'local_root':root,'chain_rows':sorted(seen),'error':error})
 # Palette values are texture CLUT slots, not indices into the CPU palette table.
 cluts=sorted({u16(rows,row*14+2) for row in all_rows})
 return {'available':True,'roots':result,'all_roots_bounded':all(v['error'] is None for v in result),
         'unique_row_count':len(all_rows),'descriptor_clut_slots':cluts}

def slot(ram,index):
 b=ram[SLOTS[index]:SLOTS[index]+SLOT_SIZE]
 if u32(b,0)==0:return {'available':False,'reason':'snapshot not published'}
 require(u32(b,0)==EXMD and u32(b,4)==1,'unsupported EXMD header')
 phase=u32(b,8);require(phase=={2:1,3:2,4:3}[index],'EXMD phase mismatch')
 require(not any(b[64:256]),'nonzero EXMD reserved header')
 epoch,operand,bank,dp,dc,pp,pc,invalid,auth,captured,db,pb=struct.unpack_from('<12I',b,12)
 require(invalid<=3 and auth<=1 and captured<=1,'invalid EXMD flags')
 for bit,p,c,n,stride,cap in ((1,dp,dc,db,14,1024),(2,pp,pc,pb,2,4096)):
  if invalid&bit:require(n==0,'invalid EXMD table has copied bytes')
  else:require(c<=cap and n==c*stride and lowram(p,n),'EXMD table extent invalid')
 reg=b[0x100:0x308]
 ds=u16(reg,0x60);dn=u16(reg,0xa0);dt=u16(reg,0x38)
 ps=u16(reg,0xe0);pn=u16(reg,0x120);pt=u16(reg,0x3a)
 result={'available':True,'phase':phase,'capture_epoch':epoch,'sequence':u32(b,60),'vm_operand':operand,'capture_base':bank,
         'auth':auth,'captured':captured,'invalid_bits':invalid,'descriptor_table':dp,'descriptor_capacity':dc,
         'palette_table':pp,'palette_capacity':pc,'descriptor_total':dt,'palette_total':pt,
         'descriptor_bank3_start':ds,'descriptor_bank3_count':dn,'palette_bank3_start':ps,'palette_bank3_count':pn}
 if not invalid&1:
  result['descriptor_total_within_capacity']=dt<=dc
  result['required_descriptor_closure']=closure(b[0x400:0x400+db],dn,ds,dt) if dt<=dc else {'available':False,'reason':'descriptor total exceeds captured capacity'}
 if not invalid&2:
  result['palette_total_within_capacity']=pt<=pc
  result['palette_bank3_bounded']=pt<=pc and ps!=0xffff and ps+pn<=pt
  required=(210,215,226)+tuple(range(256,272))
  result['required_palette_indices']=[{'local':i,'absolute':ps+i if ps!=0xffff else None,'bounded':pt<=pc and ps!=0xffff and i<pn and ps+i<pt} for i in required]
 return result

def extract_metadata(ram):
 require(len(ram)==8*1024*1024,'metadata requires 8MiB RAM')
 magic=u32(ram,BASE)
 if magic==0:return {'published':False}
 require(magic==EXMF and u32(ram,BASE+4)==1,'unsupported EXMF metadata schema')
 require(not any(ram[BASE+12:BASE+256]),'nonzero EXMF reserved header')
 snapshots={name:slot(ram,index) for name,index in (('pre',2),('post',3),('failure',4))}
 epochs=[s['capture_epoch'] for s in snapshots.values() if s['available']]
 sequences=[s['sequence'] for s in snapshots.values() if s['available']]
 return {'published':True,'schema':1,'latest_natural_sequence':u32(ram,BASE+8),'snapshots':snapshots,'all_three_present':len(epochs)==3,
         'same_capture_epoch':len(epochs)==3 and len(set(epochs))==1,
         'same_natural_sequence':len(sequences)==3 and len(set(sequences))==1}
