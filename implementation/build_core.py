#!/usr/bin/env python3
"""EX incremental core with optional guarded native battle integration.
All outputs are private candidates; no original/media writes or runtime claim.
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
def build(boot_path,out,map_eff_path=None,battle=False,map_cutin=False,title_character=False,title_fade=False,map_index=False,diagnostics=False,title_exit=False):
 need(not out.exists() and 'private' in out.absolute().parts,'Fresh private output')
 boot=boot_path.read_bytes();parts,report,_,_=music.emit(boot)
 proof=prologue.validate_original(boot);pcode,_,labels=prologue.generate(0x80206000)
 parts.append(('prologue',0x80206000,pcode))
 patches=report['patches']+[[proof['pointer_site'],proof['pointer_before'],labels['entry']]]
 target=boot; title_eff=None; title_proof=None; battle_proof=None; init_entry=report['init_entry']
 presentation_proof=None;cutin_proof=None;target_eff=None
 if map_eff_path is not None:
  import presentation_bundle
  original_eff=map_eff_path.read_bytes()
  # Keep title-only artifact as v2 provenance; final output is independently composed.
  _,title_eff,title_proof=title.transformed_copy(boot,original_eff)
  target,target_eff,presentation_proof=presentation_bundle.prepare(boot,original_eff,stage_title=True,map_cutin=map_cutin,title_character=title_character,title_fade=title_fade,title_exit=title_exit)
  cutin_proof=presentation_proof.get('map_cutin')
  need(map_eff_path.read_bytes()==original_eff,'Original MAP effect unchanged')
 elif map_cutin or title_character or title_fade or title_exit:raise ValueError('Presentation original MAP required')
 if battle:
  need(title_eff is not None,'Battle integration requires reviewed effect bank')
  import battle_bundle
  spec=importlib.util.spec_from_file_location("ex_hp_closure",ROOT/"analysis/result-display/hp_script_closure.py")
  closure=importlib.util.module_from_spec(spec);spec.loader.exec_module(closure)
  closure_proof=closure.verify(boot,original_eff)
  need(all(target_eff[lo:hi]==original_eff[lo:hi] for lo,hi in closure.RANGES),"Presentation must preserve authenticated HP script closure")
  more,new_patches,battle_proof=battle_bundle.emit(boot,target_eff,map_index=map_index,diagnostics=diagnostics)
  battle_proof["hp_script_closure"]=closure_proof
  parts.extend(more);patches.extend(new_patches);init_entry=battle_proof['init_entry']
 core=bytearray(END-BASE);regions=[]
 for name,base,data in parts:
  need(BASE<=base<base+len(data)<=END,'Core bounds')
  need(all(base+len(data)<=a or b<=base for _,a,b in regions),'Code overlap')
  core[base-BASE:base-BASE+len(data)]=data;regions.append((name,base,base+len(data)))
 if battle:
  from layout import DATA
  runtime=list(DATA.items())
 else:
  runtime=[('metadata',report['pool_metadata']),('state',report['state']),('generations',report['generations']),('payload',report['payload'])]
 for name,(a,b) in runtime:
  need(END<=a<b<=0x80800000,'High RAM runtime region')
  need(all(b<=c or d<=a for _,c,d in regions),'Runtime overlap')
  regions.append((name,a,b))
 need(len(set(p[0] for p in patches))==len(patches),'Unique patches')
 changed={0x80010000+i-2048 for i,(a,b) in enumerate(zip(boot,target)) if a!=b}
 need(not any(any(pc<=a<pc+4 for a in changed) for pc,_,_ in patches),'Title and runtime hooks disjoint')
 contract=loader.make_contract(target,sha(target),bytes(core),patches,BASE,END,init_entry)
 wrapper=loader.generate(contract,target_name='SLPS_025.29;1')
 need(loader.word(wrapper['exe'],0x30)==loader.word(boot,0x30),'Original boot stack retained')
 need(boot_path.read_bytes()==boot,'Original unchanged')
 source_paths=[Path(__file__),Path(loader.__file__),Path(music.__file__),Path(prologue.__file__),Path(title.__file__),*[ROOT/'analysis/music-cache'/n for n in ('assembler.py','shared_pool.py','chunk_bridge.py')]]
 if battle:
  source_paths += [ROOT/n for n in ['implementation/battle_bundle.py','implementation/layout.py','implementation/runtime_init.py','tools/verify_runtime_hooks.py','analysis/battle-skip/control_component.py','analysis/battle-skip/input_issuer.py','analysis/battle-skip/lifecycle_component.py','analysis/result-display/capture_component.py','analysis/result-display/native_display.py','analysis/result-display/hp_script_closure.py']]
 if diagnostics:
  need(not map_index,'Diagnostic metadata and map index code slots are exclusive')
  need(battle,'Diagnostics require battle integration')
  source_paths += [ROOT/'analysis/battle-skip/diagnostics.py',ROOT/'analysis/battle-skip/metadata_diagnostics.py']
 if map_index:
  need(battle,'Index root cancellation requires battle lifecycle')
  source_paths += [ROOT/'analysis/map-start-index/native_cache.py',ROOT/'analysis/map-start-index/contract.py']
 if presentation_proof:source_paths += [ROOT/'implementation/presentation_bundle.py']+[ROOT/p for p in presentation_proof['source_paths']]
 source_paths=list(dict.fromkeys(source_paths))
 summary={'schema':'ex-incremental-core-v1','boot_sha256':sha(boot),'core_sha256':sha(core),'wrapper_sha256':sha(wrapper['exe']),'target_boot_sha256':sha(target),'stage_title':title_proof,'presentation':presentation_proof,'map_cutin':cutin_proof,'title_character':title_character,'title_fade':title_fade,'title_exit':title_exit,'map_index':map_index,'diagnostics':diagnostics,'target_map_effect_sha256':sha(target_eff) if target_eff is not None else None,'map_effect_sha256':sha(title_eff) if title_eff is not None else None,'source_sha256':{str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in source_paths},'regions':regions,'patches':patches,'init_entry':init_entry,'battle':battle_proof,'loader_contract':contract,'prologue_original_proof':proof,'core_bytes':len(core),'wrapper_bytes':len(wrapper['exe']),'included':['music raw cache to original low RAM','guarded opening R1 callback']+(['reviewed stage-title presentation'] if title_eff is not None else [])+(['guarded native battle skip candidate'] if battle else [])+(['named MAP character cut-in removal'] if map_cutin else [])+(['title exit without blackout'] if title_exit else []),'not_included':[*(['battle skip'] if not battle else []),*(['MAP weapon character cut-in removal'] if not map_cutin else []),*(['stage title'] if title_eff is None else []),'scenario narration redirects'],'original_heap_unchanged':True,'original_input_unchanged':True,'whole_core_layout_reviewed':True,'runtime_verified':False,'media_modified':False}
 out.mkdir(parents=True)
 if title_eff is not None:
  for name,data in [('TITLE_BOOT.bin',target),('TITLE_MAP_EFF.bin',title_eff)]:
   with (out/name).open('xb') as f:f.write(data)
   need((out/name).read_bytes()==data,'Title private full readback')
 if target_eff is not None:
  with (out/'TARGET_MAP_EFF.bin').open('xb') as f:f.write(target_eff)
  need((out/'TARGET_MAP_EFF.bin').read_bytes()==target_eff,'Final effect full readback')
 for name,data in [('CORE.bin',bytes(core)),('WRAP.EXE',wrapper['exe']),('BUILD.json',(json.dumps(summary,indent=2)+'\n').encode())]:
  with (out/name).open('xb') as f:f.write(data)
  need((out/name).read_bytes()==data,'Full output readback')
 return summary
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--boot',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--map-eff',type=Path);p.add_argument('--battle',action='store_true');p.add_argument('--map-cutin',action='store_true');p.add_argument('--title-character',action='store_true');p.add_argument('--title-fade',action='store_true');p.add_argument('--map-index',action='store_true');p.add_argument('--diagnostics',action='store_true');p.add_argument('--title-exit',action='store_true');a=p.parse_args();r=build(a.boot,a.out,a.map_eff,a.battle,a.map_cutin,a.title_character,a.title_fade,a.map_index,a.diagnostics,a.title_exit);print(json.dumps({k:r[k] for k in ('core_sha256','wrapper_sha256','core_bytes','wrapper_bytes','not_included','runtime_verified','media_modified')},indent=2))
