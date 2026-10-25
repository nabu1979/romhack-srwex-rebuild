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
