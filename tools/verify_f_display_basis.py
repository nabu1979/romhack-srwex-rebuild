# SPDX-License-Identifier: MIT
"""Verify original EX/F display basis without embedding, copying or modifying game assets.
Pass authenticated original EX BOOT, MAP_EFF and EFFECT plus original F EFFECT.
This is static source/asset proof, not a game-runtime or screenshot test.
"""
from pathlib import Path
import argparse, struct, json, hashlib
from types import SimpleNamespace
def decode(data,limit=4*1024*1024):
 pos=0;bits=0;mask=0;out=bytearray()
 def byte():
  nonlocal pos
  if pos>=len(data):raise ValueError('truncated source')
  v=data[pos];pos+=1;return v
 def bit():
  nonlocal bits,mask
  if not mask:bits=byte();mask=128
  v=bool(bits&mask);mask>>=1;return v
 while True:
  if bit():out.append(byte())
  else:
   if bit():
    a=byte();b=byte();x=a*256+b;delta=(x>>3)-8192;n=x&7
    if n:n+=2
    else:
     n=byte()
     if not n:return bytes(out),pos
     n+=1
   else:
    n=(int(bit())*2+int(bit()))+2;delta=byte()-256
   if delta>=0 or len(out)+delta<0:raise ValueError('bad backreference')
   for _ in range(n):out.append(out[len(out)+delta])
  if len(out)>limit:raise ValueError('output bound')


sha=lambda b:hashlib.sha256(b).hexdigest()
def resource(effect):
 t=179*8;a=t+struct.unpack_from('<I',effect,t)[0];z=t+4+struct.unpack_from('<I',effect,t+4)[0]
 stream,n=decode(effect[a+2:z]);assert n==z-a-2
 return effect[a:a+2]+stream

def sprites(raw):
 assert len(raw)==81108 and struct.unpack_from('>H',raw,2)[0]==199
 out={}
 for i in range(181,198):
  off,uv,yp,w,h,ax,ay=struct.unpack_from('>I6H',raw,4+i*16);stride=((w+7)//8)*4
  assert 0<w<=16 and 0<h<=16 and off+stride*h<=len(raw)
  out[i]={'geometry':[w,h,ax,ay],'pixels':raw[off:off+stride*h],'palette':yp&255}
 return out

def metadata(raw):
 out=bytearray()
 for i in range(181,198):
  off,uv,yp,w,h,ax,ay=struct.unpack_from('>I6H',raw,4+i*16)
  out+=struct.pack('<HH4BhhH',5,yp&255,(uv>>4)&255,yp>>8,w,h,ax,ay,0)
 ph=4+199*16;assert struct.unpack_from('>HH',raw,ph)==(0,272)
 for row in range(17):
  c=struct.unpack_from('>16H',raw,ph+4+row*32)
  out+=struct.pack('<16H',0,*(v|0x8000 for v in c[1:]))
 return bytes(out)


v=SimpleNamespace(sha=sha,resource=resource,sprites=sprites,metadata=metadata)
def verify(b,bank,ex,f):
 assert v.sha(b)=='9cdc5cd2a63540d62a8f9c2edaa837eea6e06fb30580777a989f393f1e106f7b'
 assert v.sha(bank)=='b83aeb37ff42f80e39d09985eab75e4ed26b2032c2ea071a5cd8124448dfa982'
 assert v.sha(ex)=='d67c30b389dbc973228695671b8bcd1cdbd17c12327a9866458bfa75236affeb'
 assert v.sha(f)=='251e15bc09df6782a14e838ce631a404af2741b711cbacae58bd33a2e6390da9'
 er,fr=v.resource(ex),v.resource(f);es,fs=v.sprites(er),v.sprites(fr);em,fm=v.metadata(er),v.metadata(fr)
 for i in es: assert es[i]['geometry']==fs[i]['geometry'] and es[i]['pixels']==fs[i]['pixels']
 diff=[i for i,(a,z)in enumerate(zip(em,fm))if a!=z];assert diff==[*range(2,157,14),658,690,722]
 nm=bytearray(em)
 for i in range(2,157,14):assert nm[i]==16;nm[i]=13
 for i in (658,690,722):assert nm[i:i+2]==bytes.fromhex('bdff');nm[i]=255
 assert nm==fm
 assert sha(fm)=='97cf3ed6c712958f6ec3ed1126f54d04b218e93f7cbd5b5baa8b285b8893ab7b'
 off,uv,yp,w,h,ax,ay=struct.unpack_from('>I6H',er,4+184*16)
 miss_runs=[]
 for y in (230,231):
  row=[]
  for x in (99,100,101):
   xx=x-(uv>>4);yy=y-(yp>>8);pixel=er[off+yy*4+xx//2]
   row.append(pixel>>4 if xx%2==0 else pixel&15)
  miss_runs.append(row)
 assert miss_runs==[[2,2,2],[1,1,1]]
 # EX instruction and data identity independently decoded at the listed addresses.
 gates={0x80055ab8:0x96e2ffe5,0x80055ac0:0x00021400,0x80055ac4:0x00021cc3,0x80055ad4:0x96e2ffe7,0x80055adc:0x00021400,0x80055ae0:0x00021cc3,0x8005c5a0:0x90a20001,0x8005c5a4:0x90a30000,0x8005c5a8:0x00021200,0x8005c5ac:0x00623025,0x8005c5e4:0x84820004,0x8005c5e8:0x00071c00,0x8005c5ec:0x00031c03,0x8005c5f0:0x00431821,0x8005c61c:0xa4830004,0x80055f94:0x000218c0,0x80055f98:0x00621823,0x80055f9c:0x00031840,0x80056bb8:0x9443000c,0x80056bbc:0x25efffff,0x80056bc0:0x1060000a,0x80056bd0:0x10400006,0x80056be0:0x01e37821,0x80056be4:0x080157e2,0x80055d30:0x9482000c,0x80055d38:0x01224821,0x80055d50:0x9442000c,0x80055d58:0x1440ffcd,0x80054330:0xac700014,0x80054334:0xac790018,0x800554dc:0x8e040014,0x800554e0:0x8e050018,0x800554e4:0x96060004,0x800554ec:0x0c015670,0x80055a1c:0x3c028013,0x80055a20:0x8c423f70,0x80055a30:0xafb10054,0x8005fa1c:0x240600ff,0x8005fa3c:0x0c02be10,0x800af870:0x8c633c3c,0x800af89c:0x94640000,0x800af8a0:0x0c02ae07,0x800ab820:0x2442a914,0x800ab834:0x2442e2d0,0x800ab83c:0x3063ffff,0x800ab858:0x00822025,0x800ab860:0xa0a40000,0x800b03e8:0x12020025,0x80133c3c:0x8019a068,0x8011a918:0x1ff,0x80122758:0x80122718,0x80122754:0x80100c98,0x800fe80c:0x8c42003c,0x800fe814:0x0040f809}
 for pc,w in gates.items(): assert struct.unpack_from('<I',b,pc-0x8000f800)[0]==w,hex(pc)
 assert bank[0x135d:0x1363]==bytes.fromhex('fa4440000000')
 assert b[0x8004d11c-0x8000f800:].startswith(b'DrawSync(%d)...')
 roots=[]
 for name,lo,hi,pin in [('digits',0x133a,0x13f0,'de096450d4467bb669992d15ae884f8b008d98e9751c42544691252d2bb19913'),('gauge',0x15b1,0x1653,'8724db8ce41f47cf97bdfb8339c569a99958178cbca5ca972e9e15c05f2d3604')]:
  assert v.sha(bank[lo:hi])==pin;roots.append(dict(name=name,start=lo,end=hi,sha256=pin))
 report=dict(schema='ex-f-direct-display-audit-v1',boot_sha256=v.sha(b),map_sha256=v.sha(bank),EX_effect_sha256=v.sha(ex),F_effect_sha256=v.sha(f),EX_resource_sha256=v.sha(er),F_resource_sha256=v.sha(fr),EX_metadata_sha256=v.sha(em),normalized_metadata_sha256=v.sha(nm),normalization_offsets=diff,all_17_pixels_and_geometry_equal=True,sprites=[dict(index=i,geometry=es[i]['geometry'],pixels_sha256=v.sha(es[i]['pixels']),EX_palette=es[i]['palette'],F_palette=fs[i]['palette'])for i in es],instruction_gates=len(gates),miss_atlas_runs=miss_runs,native_roots=roots,fixedpoint={'renderer':'80055AB8 signed raw /8','FA44':'8005C5A0 little endian signed16 X/Y, mirror and saturation retained','digit_advance_raw':64,'digit_advance_pixels':8},chain={'rows':46,'backing_capacity':512,'packet_capacity':64,'descriptor_range':[181,227],'lease_bytes':644,'registered_count_clips_chain':False,'bounds_walk':'80055C78..80055D58','render_walk':'80055F88..80056BE8'},unpack_guard={'FB0C':'8005F9C8','unpack':'800AF840','a2':255,'owner_pointer':'80133C3C','expected_owner':'8019A068','table':'8011A918','table_u16':511,'flag_base':'8014E2D0','flag_index':'(ownerID+511)&65535','same_owner_id_required':True,'FF_excludes_extra_mutators':'800B03E8 -> 800B0480'},packets={'header_pair':'8014B274/8014B278','original_pair':['80190A1C','8019001C'],'bytes_each':2560,'swap':False,'select_by':'80133F70','retirement_fence':'800FE7C4(0), require0','SDK_pointer':'80122758=80122718','SDK_slot':'80122754=80100C98'},runtime_verified=False,limitations=['F original MAP/BOOT not recovered here; root hash equality references previously recorded F values, EX originals directly pinned.','Actual screen composition, menu coexistence, async renderer behavior require gameplay verification.'])
 return report

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('ex-boot','ex-map','ex-effect','f-effect'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--out',type=Path)
 a=p.parse_args();r=verify(*(q.read_bytes()for q in (a.ex_boot,a.ex_map,a.ex_effect,a.f_effect)))
 result=json.dumps(r,indent=2)+'\n'
 if a.out:a.out.write_text(result)
 print(result,end='')
