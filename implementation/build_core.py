#!/usr/bin/env python3
"""EX incremental core: music raw cache + guarded prologue callback only.
No battle skip is claimed. Optional reviewed title transform; no original/media writes.
"""
import argparse,hashlib,importlib.util,json,struct,sys,zlib
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'analysis/music-cache'))
import build_component as music
sys.path.insert(0,str(ROOT/'analysis/presentation'))
import prologue_callback as prologue
import stage_title_plan as title
sys.path.insert(0,str(ROOT/'implementation/loader'))
import resident_loader as loader
BASE,END=0x80200000,0x80210000

def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(data):return hashlib.sha256(data).hexdigest()
def build(boot_path,out,map_eff_path=None):
 need(not out.exists() and 'private' in out.absolute().parts,'Fresh private output')
 boot=boot_path.read_bytes();parts,report,_,_=music.emit(boot)
 proof=prologue.validate_original(boot);pcode,_,labels=prologue.generate(0x80206000)
 parts.append(('prologue',0x80206000,pcode));core=bytearray(END-BASE);regions=[]
 for name,base,data in parts:
  need(BASE<=base<base+len(data)<=END,'Core bounds')
  need(all(base+len(data)<=a or b<=base for _,a,b in regions),'Code overlap')
  core[base-BASE:base-BASE+len(data)]=data;regions.append((name,base,base+len(data)))
 for name,(a,b) in [('metadata',report['pool_metadata']),('state',report['state']),('generations',report['generations']),('payload',report['payload'])]:
  need(END<=a<b<=0x80800000,'High RAM runtime region')
  need(all(b<=c or d<=a for _,c,d in regions),'Runtime overlap')
  regions.append((name,a,b))
 patches=report['patches']+[[proof['pointer_site'],proof['pointer_before'],labels['entry']]]
 need(len(set(p[0] for p in patches))==len(patches),'Unique patches')
 target=boot; title_eff=None; title_proof=None
 if map_eff_path is not None:
  original_eff=map_eff_path.read_bytes();target,title_eff,title_proof=title.transformed_copy(boot,original_eff)
  need(map_eff_path.read_bytes()==original_eff,'Original MAP effect unchanged')
  changed={0x80010000+i-2048 for i,(a,b) in enumerate(zip(boot,target)) if a!=b}
  need(not any(any(pc<=a<pc+4 for a in changed) for pc,_,_ in patches),'Title and runtime hooks disjoint')
 contract=loader.make_contract(target,sha(target),bytes(core),patches,BASE,END,report['init_entry'])
 wrapper=loader.generate(contract,target_name='SLPS_025.29;1')
 need(loader.word(wrapper['exe'],0x30)==loader.word(boot,0x30),'Original boot stack retained')
 need(boot_path.read_bytes()==boot,'Original unchanged')
 source_paths=[Path(__file__),Path(loader.__file__),Path(music.__file__),Path(prologue.__file__),Path(title.__file__),*[ROOT/'analysis/music-cache'/n for n in ('assembler.py','shared_pool.py','chunk_bridge.py')]]
 summary={'schema':'ex-incremental-core-v1','boot_sha256':sha(boot),'core_sha256':sha(core),'wrapper_sha256':sha(wrapper['exe']),'target_boot_sha256':sha(target),'stage_title':title_proof,'map_effect_sha256':sha(title_eff) if title_eff is not None else None,'source_sha256':{str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in source_paths},'regions':regions,'patches':patches,'init_entry':report['init_entry'],'loader_contract':contract,'prologue_original_proof':proof,'core_bytes':len(core),'wrapper_bytes':len(wrapper['exe']),'included':['music raw cache to original low RAM','guarded opening R1 callback']+(['reviewed stage-title presentation'] if title_eff is not None else []),'not_included':['battle skip',*(['stage title'] if title_eff is None else []),'scenario narration redirects'],'original_heap_unchanged':True,'original_input_unchanged':True,'whole_core_layout_reviewed':True,'runtime_verified':False,'media_modified':False}
 out.mkdir(parents=True)
 if title_eff is not None:
  for name,data in [('TITLE_BOOT.bin',target),('TITLE_MAP_EFF.bin',title_eff)]:
   with (out/name).open('xb') as f:f.write(data)
   need((out/name).read_bytes()==data,'Title private full readback')
 for name,data in [('CORE.bin',bytes(core)),('WRAP.EXE',wrapper['exe']),('BUILD.json',(json.dumps(summary,indent=2)+'\n').encode())]:
  with (out/name).open('xb') as f:f.write(data)
  need((out/name).read_bytes()==data,'Full output readback')
 return summary
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--boot',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--map-eff',type=Path);a=p.parse_args();r=build(a.boot,a.out,a.map_eff);print(json.dumps({k:r[k] for k in ('core_sha256','wrapper_sha256','core_bytes','wrapper_bytes','not_included','runtime_verified','media_modified')},indent=2))
