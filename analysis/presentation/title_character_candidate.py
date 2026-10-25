# SPDX-License-Identifier: MIT
"""EX stage-title route-motion draw suppression; pure original-input recipe.
All jobs and their palette, timing, signal and cleanup operations remain native.
Only two shared draw-enable opcodes become native draw-disable opcodes.
"""
import hashlib,struct
BOOT_SHA='9cdc5cd2a63540d62a8f9c2edaa837eea6e06fb30580777a989f393f1e106f7b'
EFF_SHA='b83aeb37ff42f80e39d09985eab75e4ed26b2032c2ea071a5cd8124448dfa982'
SPAWNS=(0x1917,0x1923,0x192f,0x193b,0x1947,0x1953,0x1963,0x196f)
CHILDREN=(0x1a3a,0x1be9,0x1bf2,0x1bfc,0x1c64,0x1c6d,0x1c8a,0x1c95)
KEEP=(0x1877,0x1894,0x18a7,0x18ba,0x18ea)
KEPT_CHILDREN=(0x19ea,0x19fe,0x1a15,0x1a26,0x1c77)
DRAW_SITES=(0x1a59,0x1c33)
ALIASES={0x1bef:0x1a3f,0x1bf9:0x1a3f,0x1c92:0x1a3f,
         0x1c6a:0x1c01,0x1c74:0x1c01,0x1c9d:0x1c01}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def target(eff,off):return off+9+int.from_bytes(eff[off+9:off+11],'little',signed=True)
def plan(boot,eff):
 need(sha(boot)==BOOT_SHA and sha(eff)==EFF_SHA,'Original EX identities')
 gates={0x80116f60:0x80059514,0x80116f64:0x8005952c,
 0x80059530:0x2403fffd,0x80059534:0x00431024,0x80059538:0xac820000,
 0x80055aa0:0x30830003,0x80055aa4:0x14620451,
 0x8005585c:0x30420001,0x80058410:0x00431024,0x8005841c:0x00431025}
 for pc,w in gates.items():need(struct.unpack_from('<I',boot,pc-0x8000f800)[0]==w,'Native draw/scheduler proof')
 for off,dest in zip(SPAWNS+KEEP,CHILDREN+KEPT_CHILDREN):need(eff[off]==0xf0 and target(eff,off)==dest,'Exact title job linkage')
 for off in SPAWNS:need(eff[off+7:off+9]==bytes((0x11,0xc0)),'Initially active but draw-disabled descriptor')
 for off,dest in ALIASES.items():need(eff[off]==0xf9 and off+1+int.from_bytes(eff[off+1:off+3],'little',signed=True)==dest,'Companion convergence')
 for off in DRAW_SITES:need(eff[off-2:off+1]==bytes((0xf6,0x81,0xc3)),'Draw enable after native signal1 wait')
 # Kept title/number jobs still use their original draw-enable sites.
 for off in (0x19fa,0x1a11,0x1a22,0x1a36,0x1c86):need(eff[off]==0xc3,'Retained title draw enable')
 patches=[(off,bytes((0xc3,)),bytes((0xc4,)))for off in DRAW_SITES]
 return patches,{'schema':'ex-title-character-candidate-v2','suppressed_draw_sites':list(DRAW_SITES),
 'suppressed_draw_job_entries':list(SPAWNS),'retained_title_job_entries':list(KEEP),
 'all_original_jobs_retained':True,'original_job_timing_signals_cleanup_preserved':True,
 'retained_root_hold_cleanup':True,'removed_global_palette_coefficient_preserved':True,
 'global_palette_operations_preserved_by_retaining_jobs':True,
 'map_weapon_effects_unchanged':True,'source_draw_partition_verified':True,
 'visual_character_attribution_verified':False,'runtime_verified':False,'integrated':False}
def transformed_copy(boot,eff):
 patches,facts=plan(boot,eff);out=bytearray(eff)
 for off,before,after in patches:
  need(out[off:off+1]==before,'Preimage');out[off:off+1]=after
 need(len(out)==len(eff) and {i for i,(a,b)in enumerate(zip(eff,out))if a!=b}==set(DRAW_SITES),'Only two draw opcodes changed')
 return bytes(out),facts
