# SPDX-License-Identifier: MIT
"""Bounded source proof for EX HP CPU scripts, not general MAP relocation.
Reads authenticated original files; emits offsets/semantics, never asset payloads.
"""
import hashlib, struct
BOOT_SHA='9cdc5cd2a63540d62a8f9c2edaa837eea6e06fb30580777a989f393f1e106f7b'
MAP_SHA='b83aeb37ff42f80e39d09985eab75e4ed26b2032c2ea071a5cd8124448dfa982'
RANGES=((0x133a,0x13f0),(0x15b1,0x1653),(0x16bf,0x16d1))
def verify(boot,bank):
 if hashlib.sha256(boot).hexdigest()!=BOOT_SHA or hashlib.sha256(bank).hexdigest()!=MAP_SHA:raise ValueError('Original identity')
 commands={};edges=[];children=[]
 for lo,hi in RANGES:
  p=lo
  while p<hi:
   op=bank[p];n=1;target=None
   if op<0xbf:pass # Native delay byte; no pointer substitution.
   elif op in (0xbf,0xc0,0xf5,0xf6):n=2
   elif op in (0xc1,0xc2,0xc3,0xc4,0xc5,0xc7,0xed,0xff):pass
   elif op==0xf0:
    n=12
    if bank[p+1]&0x80==0:raise ValueError('Absolute child selector not admitted')
    target=p+9+int.from_bytes(bank[p+9:p+11],'little',signed=True);children.append(target)
   elif op==0xf9:n=3;target=p+1+int.from_bytes(bank[p+1:p+3],'little',signed=True)
   elif op in (0xf7,0xf8):n=4;target=p+2+int.from_bytes(bank[p+2:p+4],'little',signed=True)
   elif op==0xfa:
    sub=bank[p+1]
    if sub not in (0x44,0xf2):raise ValueError('Unreviewed FA handler')
    n=6 if sub==0x44 else 3
   elif op==0xfb:
    sub=bank[p+1]
    sizes={0:3,2:5,4:3,5:4,12:3,13:2}
    if sub not in sizes:raise ValueError('Unreviewed FB handler')
    n=sizes[sub]
    if sub==2:target=p+3+int.from_bytes(bank[p+3:p+5],'little',signed=True)
   else:raise ValueError('Unreviewed script opcode')
   if p+n>hi:raise ValueError('Truncated command')
   commands[p]=(op,n)
   if target is not None:edges.append((p,target))
   p+=n
 for source,target in edges:
  if target not in commands:raise ValueError('Branch leaves authenticated command boundary')
  if not any(lo<=source<hi and lo<=target<hi for lo,hi in RANGES):raise ValueError('Cross-root relative edge')
 expected=(0x136f,0x15d2,0x1627,0x1632,0x163d,0x1648)
 if tuple(children)!=expected:raise ValueError('Child closure changed')
 return {'command_count':len(commands),'relative_edges':edges,'child_entries':children,'ranges':RANGES,
  'native_sources':{'interpreter':0x80059268,'F0':0x8005a748,'F7':0x8005ac18,'F8':0x8005aca0,'F9':0x8005ad00,'FB02':0x8005eb04,'queue_pointer_store':0x800585a8,'task_pointer_store':0x800555b0},
  'full_32bit_cpu_script_pointers':True,'original_gpu_metadata_and_packet_destinations_unchanged':True,
  'general_map_relocation_claimed':False,'runtime_verified':False}
if __name__=='__main__':
 import argparse,json
 from pathlib import Path
 p=argparse.ArgumentParser();p.add_argument('boot',type=Path);p.add_argument('map',type=Path);a=p.parse_args();print(json.dumps(verify(a.boot.read_bytes(),a.map.read_bytes()),indent=2))
