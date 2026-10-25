# SPDX-License-Identifier: MIT
"""Read-only bounded DuckStation v82/v92 / raw 8MiB diagnostic extractor.
No emulator state loading, code execution, network, or output media writes.
"""
import argparse, hashlib, json, lzma, struct, zlib
from pathlib import Path
MAX_STATE=32*1024*1024
MAX_FILE=64*1024*1024
RAM_SIZE=8*1024*1024
DIAG_OFFSET=0x21F000
DIAG_SIZE=256
MAGIC=0x47445845
VERSION=1
SUPPORTED_VERSIONS=(1,2)
B8_FIELDS=('desc_table','palette_table','desc_bank0_start','palette_bank3_start','desc_bank0_count','desc_total','desc_capacity','palette_bank3_count','palette_total','palette_capacity','shared_image_base')
FIELDS=('magic','version','status','latest_stage','first_reject_stage','control_generation','vm_operand','depth','callback','renderer_flags','renderer_pool','display_flags','map_flags','owner','owner_a0','capture_auth','capture_captured','capture_epoch','capture_base','result18_flags','result20_flags','control_phase','receipt_phase','snapshot_published')
HEADER_SIZE=216

def require(ok,why):
 if not ok: raise ValueError(why)
def u32(data,off):
 require(0<=off<=len(data)-4,'truncated uint32')
 return struct.unpack_from('<I',data,off)[0]
def marker(text):return struct.pack('<I',len(text))+text

def unpack_state(data):
 require(HEADER_SIZE<=len(data)<=MAX_FILE,'state file size outside bounds')
 require(u32(data,0)==0x43435544,'not a DuckStation state')
 version=u32(data,4)
 require(version in (82,92),'unsupported DuckStation state version (only 82/92 verified)')
 kind,packed,size,off=struct.unpack_from('<4I',data,200)
 require(kind in ((0,1,2) if version==82 else (0,1,2,3)),'unsupported compression for state version')
 require(0<size<=MAX_STATE and HEADER_SIZE<=off<=len(data),'invalid payload bounds')
 if kind==0:
  require(off+size<=len(data),'truncated plain payload');out=data[off:off+size]
 else:
  require(0<packed<=MAX_STATE and off+packed<=len(data),'invalid compressed payload bounds')
  src=data[off:off+packed]
  if kind==1:
   d=zlib.decompressobj();out=d.decompress(src,size+1)
   require(d.eof and not d.unused_data and not d.unconsumed_tail,'truncated, extra or oversized Deflate stream')
  elif kind==2:
   try:import zstandard as z
   except ImportError:raise ValueError('Zstandard module unavailable; supply raw 8MiB RAM or uncompressed state; do not auto-install')
   try:p=z.get_frame_parameters(src)
   except z.ZstdError as e:raise ValueError('invalid Zstandard frame') from e
   require(p.content_size in (z.CONTENTSIZE_UNKNOWN,size),'Zstandard declared size mismatch')
   require(p.window_size<=MAX_STATE,'Zstandard window exceeds cap')
   try:out=z.ZstdDecompressor(max_window_size=MAX_STATE//1024).decompress(src,max_output_size=size,allow_extra_data=False)
   except z.ZstdError as e:raise ValueError('invalid or oversized Zstandard payload') from e
  elif kind==3:
   d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=64*1024*1024);out=d.decompress(src,max_length=size+1)
   require(d.eof and not d.unused_data,'truncated, extra or oversized XZ stream')
  else:raise ValueError('unsupported compression type')
 require(len(out)==size,'uncompressed size mismatch')
 return out,kind

def ram_from_state(payload,version=92):
 require(version in (82,92),'unsupported Bus layout version')
 # We do not deserialize CPU/game state. Locate a uniquely bounded Bus section
 # and corroborate its complete RAM extent with the next DMA marker.
 needle=marker(b'Bus');pos=0;matches=[]
 while True:
  pos=payload.find(needle,pos)
  if pos<0:break
  start=pos+len(needle);pos+=1
  if start+64+RAM_SIZE+45>len(payload):continue
  if u32(payload,start)!=RAM_SIZE:continue
  ram_start=start+64;tail=ram_start+RAM_SIZE+40
  tty=u32(payload,tail)
  if tty>(65536 if version==82 else 512):continue
  end=tail+4+tty
  if end+8>len(payload) or payload[end]not in(0,1):continue
  if payload[end+1:end+8]!=marker(b'DMA'):continue
  matches.append(ram_start)
 require(len(matches)==1,'no unique validated 8MiB Bus RAM section')
 start=matches[0];return payload[start:start+RAM_SIZE],start

def read_input(path,raw=False):
 with Path(path).open('rb') as f:data=f.read(MAX_FILE+1)
 require(len(data)<=MAX_FILE,'file exceeds cap')
 if raw:
  require(len(data)==RAM_SIZE,'raw RAM must be exactly 8MiB');return data,{'format':'raw-8MiB'}
 payload,kind=unpack_state(data);version=u32(data,4);ram,start=ram_from_state(payload,version)
 return ram,{'format':f'duckstation-v{version}','compression':kind,'ram_offset_in_payload':start}

def extract(ram,magic=MAGIC,version=None):
 require(len(ram)==RAM_SIZE,'RAM length')
 require(magic==MAGIC,'unsupported diagnostic magic')
 actual=u32(ram,DIAG_OFFSET+4)
 require(actual in SUPPORTED_VERSIONS,'unsupported diagnostic schema')
 require(version is None or version==actual,'diagnostic version does not match requested schema')
 version=actual
 sig=struct.pack('<II',magic,version)
 require(ram[DIAG_OFFSET:DIAG_OFFSET+8]==sig,'diagnostic magic/version absent at reserved address')
 require(ram.count(sig)==1,'ambiguous diagnostic signature')
 record=ram[DIAG_OFFSET:DIAG_OFFSET+DIAG_SIZE]
 words=[u32(record,i) for i in range(0,DIAG_SIZE,4)]
 require(words[2]<=2 and words[23]<=1,'invalid diagnostic status/publication flag')
 require(not any(words[40 if version==1 else 51:]),'nonzero reserved diagnostic bytes')
 fields=dict(zip(FIELDS,words[:24]))
 if version==2:fields.update(zip(B8_FIELDS,words[40:51]))
 return {'address':'0x8021F000','record_sha256':hashlib.sha256(record).hexdigest(),
         'snapshot_complete':words[23]==1,'fields':fields,
         'prefix':words[24:40]}


def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('input');p.add_argument('--raw-ram',action='store_true')
 p.add_argument('--magic',default=MAGIC,type=lambda x:int(x,0));p.add_argument('--version',default=None,type=lambda x:int(x,0),help='require schema version; default auto-detects supported 1/2');a=p.parse_args()
 try:
  require(0<=a.magic<=0xffffffff and (a.version is None or 0<=a.version<=0xffffffff),'signature range')
  ram,meta=read_input(a.input,a.raw_ram);result=extract(ram,a.magic,a.version);result.update(meta)
  from skip_metadata import extract_metadata
  result['renderer_metadata']=extract_metadata(ram)
  print(json.dumps(result,indent=2))
 except (ValueError,OSError,zlib.error,lzma.LZMAError) as e:p.exit(2,'Cannot extract: '+str(e)+'\n')
if __name__=='__main__':main()
