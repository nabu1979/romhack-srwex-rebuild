# SPDX-License-Identifier: MIT
# Self-authored MIPS emitter reused from SRW3 native_cache.py.
import struct
REG='zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split();R={x:i for i,x in enumerate(REG)}
def need(x,s):
 if not x:raise ValueError(s)
class Assembler:
 def __init__(self,base):self.base=base;self.rows=[];self.labels={};self.fix=[];self.policy=[]
 def label(self,s):need(s not in self.labels,'Unique label');self.labels[s]=self.base+4*len(self.rows)
 def emit(self,w,s):self.rows.append({'pc':self.base+4*len(self.rows),'word':w,'asm':s})
 def i(self,op,t,s,n,name):self.emit(op<<26|R[s]<<21|R[t]<<16|(n&65535),f'{name} {t},{s},{n}')
 def rr(self,fn,d,s,t,name):self.emit(R[s]<<21|R[t]<<16|R[d]<<11|fn,f'{name} {d},{s},{t}')
 def shift(self,fn,d,t,n,name):self.emit(R[t]<<16|R[d]<<11|n<<6|fn,f'{name} {d},{t},{n}')
 def li(self,t,n):
  if -32768<=n<=32767:self.i(9,t,'zero',n,'addiu')
  else:self.i(15,t,'zero',n>>16,'lui');self.i(13,t,t,n&65535,'ori')
 def addr(self,t,label):self.fix.append((len(self.rows),label,'hi'));self.i(15,t,'zero',0,'lui');self.fix.append((len(self.rows),label,'lo'));self.i(13,t,t,0,'ori')
 def mov(self,d,s):self.rr(33,d,s,'zero','addu')
 def add(self,t,s,n):self.i(9,t,s,n,'addiu')
 def mem(self,op,t,n,s,owner=None,span=4,width=4):
  names={35:'lw',36:'lbu',37:'lhu',43:'sw'}
  if owner is not None:self.policy.append({'pc':self.base+4*len(self.rows),'kind':'Write' if op==43 else 'Read','address':owner,'bytes':span,'width':width})
  self.i(op,t,s,n,names[op])
 def lw(self,t,n,s,owner=None,span=4):self.mem(35,t,n,s,owner,span)
 def sw(self,t,n,s,owner=None,span=4):self.mem(43,t,n,s,owner,span)
 def b(self,op,s,t,label):self.fix.append((len(self.rows),label,'branch'));self.emit(op<<26|R[s]<<21|R[t]<<16,f'branch{op} {s},{t},{label}')
 def j(self,target,link=False):
  if isinstance(target,str):self.fix.append((len(self.rows),target,'jump'));v=0
  else:v=target
  self.emit((3 if link else 2)<<26|(v>>2&0x3ffffff),f'{"jal" if link else "j"} {target}')
 def jr(self,r):self.emit(R[r]<<21|8,'jr '+r)
 def nop(self):self.emit(0,'nop')
 def finish(self):
  for i,l,k in self.fix:
   r=self.rows[i];v=self.labels[l]
   if k=='branch':v=(v-r['pc']-4)//4;need(-32768<=v<=32767,'Branch range')
   if k=='jump':v=v>>2&0x3ffffff
   if k=='hi':v=v>>16
   r['word']|=v&(0x3ffffff if k=='jump'else 65535)
  return b''.join(struct.pack('<I',r['word'])for r in self.rows)
