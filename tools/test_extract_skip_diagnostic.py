# SPDX-License-Identifier: MIT
"""Synthetic containers only, not proof of any actual DuckStation save state."""
import struct,zlib,lzma
import extract_skip_diagnostic as x
ram=bytearray(x.RAM_SIZE);struct.pack_into('<II',ram,x.DIAG_OFFSET,x.MAGIC,x.VERSION)
struct.pack_into('<I',ram,x.DIAG_OFFSET+92,1)
payload=b'synthetic-prefix'+x.marker(b'Bus')+struct.pack('<I',x.RAM_SIZE)+bytes(60)+ram+bytes(40)+struct.pack('<I',0)+b'\0'+x.marker(b'DMA')
def container(kind,data=payload,size=None):
 if kind==0:p=data
 elif kind==1:p=zlib.compress(data)
 elif kind==2:
  import zstandard;p=zstandard.ZstdCompressor().compress(data)
 else:p=lzma.compress(data)
 h=bytearray(216);struct.pack_into('<II',h,0,0x43435544,92);struct.pack_into('<4I',h,200,kind,len(p),len(data)if size is None else size,216)
 return h+p
for k in range(4):
 p,kind=x.unpack_state(container(k));r,_=x.ram_from_state(p);assert r==ram and x.extract(r)['snapshot_complete']
def rejects(fn):
 try:fn()
 except (ValueError,zlib.error,lzma.LZMAError):return
 raise AssertionError('invalid input accepted')
for offset,value in ((4,93),(200,99),(208,x.MAX_STATE+1),(212,0)):
 b=container(0);struct.pack_into('<I',b,offset,value);rejects(lambda:x.unpack_state(b))
for k in (1,2,3):rejects(lambda:x.unpack_state(container(k,size=100)))
rejects(lambda:x.unpack_state(container(0)[:-1]))
rejects(lambda:x.ram_from_state(payload+payload))
rejects(lambda:x.ram_from_state(payload.replace(x.marker(b'DMA'),b'xxxxxxx')))
bad=bytearray(ram);bad[0:8]=bad[x.DIAG_OFFSET:x.DIAG_OFFSET+8];rejects(lambda:x.extract(bad))
bad=bytearray(ram);bad[x.DIAG_OFFSET+160]=1;rejects(lambda:x.extract(bad))
rejects(lambda:x.extract(ram,version=2))
print('PASS synthetic v92 None/Deflate/Zstd/XZ; bounds, version, bomb-size, unique Bus/signature, reserved bytes. No actual user state tested.')

# v82 official historical layout; XZ did not exist in that format.
for k in (0,1,2):
 b=container(k);struct.pack_into('<I',b,4,82)
 p,_=x.unpack_state(b);r,_=x.ram_from_state(p,82);assert r==ram
b=container(3);struct.pack_into('<I',b,4,82);rejects(lambda:x.unpack_state(b))
b=container(0);struct.pack_into('<I',b,4,83);rejects(lambda:x.unpack_state(b))
print('PASS verified historical v82 None/Deflate/Zstd, rejects v82 XZ and unverified v83')

# EXDG versions have different reserved tails. Never reinterpret v1 slack.
v2=bytearray(ram);struct.pack_into('<I',v2,x.DIAG_OFFSET+4,2)
values=(0x8018E41C,0x8018D41C,0,96,198,198,1024,272,368,4096,0x8019C000)
struct.pack_into('<11I',v2,x.DIAG_OFFSET+160,*values)
r=x.extract(v2);assert r['fields']['version']==2
assert tuple(r['fields'][k] for k in x.B8_FIELDS)==values
assert x.extract(v2,version=2)==r
assert not any(k in x.extract(ram)['fields'] for k in x.B8_FIELDS)
rejects(lambda:x.extract(v2,version=1))
for off in (204,252):
 bad=bytearray(v2);bad[x.DIAG_OFFSET+off]=1;rejects(lambda:x.extract(bad))
bad=bytearray(v2);struct.pack_into('<I',bad,x.DIAG_OFFSET+4,3);rejects(lambda:x.extract(bad))
bad=bytearray(v2);bad[:8]=bad[x.DIAG_OFFSET:x.DIAG_OFFSET+8];rejects(lambda:x.extract(bad))
print('PASS EXDG v1/v2 auto-detection, exact B8 field order, per-schema reserved tails, mismatch/unknown/duplicate rejection')
