# SPDX-License-Identifier: MIT
"""Synthetic EXMF/EXMD only. No user state or media writes."""
import struct
import skip_metadata as x

def fixture():
 r=bytearray(8*1024*1024)
 struct.pack_into('<III',r,x.BASE,x.EXMF,1,7)
 for index,phase in ((2,1),(3,2),(4,3)):
  o=x.SLOTS[index]
  struct.pack_into('<16I',r,o,x.EXMD,1,phase,5,0x801c000f,0x801c0000,0x80180000,1024,0x80170000,4096,0,1,1,1024*14,4096*2,7)
  for p,v in ((0x60,100),(0xa0,300),(0x38,500),(0xe0,50),(0x120,300),(0x3a,500)):
   struct.pack_into('<H',r,o+0x100+p,v)
  # Root 1 chains to row 401, deliberately outside bank3 but within table total.
  struct.pack_into('<H',r,o+0x400+101*14+12,300)
 return r

def rejects(fn):
 try:fn()
 except ValueError:return
 raise AssertionError('invalid accepted')
r=fixture();d=x.extract_metadata(r)
assert d['same_capture_epoch'] and d['same_natural_sequence']
s=d['snapshots']['failure'];assert s['required_descriptor_closure']['all_roots_bounded']
assert s['required_descriptor_closure']['roots'][0]['chain_rows']==[101,401]
assert all(v['bounded'] for v in s['required_palette_indices'])
assert not x.extract_metadata(bytes(len(r)))['published']
r=fixture();struct.pack_into('<I',r,x.SLOTS[2],0)
d=x.extract_metadata(r);assert not d['all_three_present'] and d['snapshots']['failure']['available']
r=fixture();struct.pack_into('<I',r,x.SLOTS[2]+60,6)
assert not x.extract_metadata(r)['same_natural_sequence']
for off,value in ((x.BASE+4,2),(x.BASE+12,1),(x.SLOTS[4]+64,1),(x.SLOTS[4]+28,1025),(x.SLOTS[4]+24,0x801ffffe),(x.SLOTS[4]+52,1)):
 r=fixture();struct.pack_into('<I',r,off,value);rejects(lambda:x.extract_metadata(r))
r=fixture();struct.pack_into('<H',r,x.SLOTS[4]+0x400+101*14+12,0xffff)
assert not x.extract_metadata(r)['snapshots']['failure']['required_descriptor_closure']['all_roots_bounded']
r=fixture();struct.pack_into('<I',r,x.SLOTS[4]+40,1);struct.pack_into('<I',r,x.SLOTS[4]+52,0)
assert 'required_descriptor_closure' not in x.extract_metadata(r)['snapshots']['failure']
print('PASS synthetic EXMD bounds, publication, sequence mismatch, unavailable PRE, root closure/overflow, palette mapping, invalid flags')
