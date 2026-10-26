# SPDX-License-Identifier: MIT
"""Explicit new-directory-only EX BIN/CUE writer; no CHD conversion or upload.

A reviewed plan hash and BUILD hash are mandatory. Sector generation is shared
with the readonly planner. Failed output is left for inspection, never reused.
"""
import argparse, hashlib, json, os, re
from contextlib import ExitStack
from pathlib import Path
import plan_media as p
need=p.need

def stable_record(path):
    with p.regular(path) as f:
        before=p.fingerprint(f);digest=p.hashfile(f)
        need(before==p.fingerprint(f),'Artifact changed while hashing')
        return before,digest

def fresh_directory(path):
    path=Path(os.path.abspath(path))
    need(path.parent.resolve()==path.parent,'Unaliased output parent')
    need(not os.path.lexists(path),'Output must not already exist')
    path.mkdir(mode=0o700)
    need(path.resolve()==path,'Unaliased created output')
    return path

def exclusive(path):
    return os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600),'wb')

def normalized(obj):
    return json.loads(json.dumps(obj,sort_keys=True))

def verify_sector_pairs(report,pairs):
    rows=report['changed_sectors'];need(len(rows)==len({r['lba']for r in rows}),'Unique reviewed sectors')
    need(set(pairs)=={r['lba']for r in rows},'Exact reviewed sector set')
    for r in rows:
        before,after=pairs[r['lba']]
        need(len(before)==len(after)==p.RAW and before!=after,'Changed raw sector pair')
        need(p.sha(before)==r['before_sha256'] and p.sha(after)==r['after_sha256'],'Reviewed sector hashes')
    need(report['track1_sectors']-1 not in pairs,'Last data parity exception preserved')

def write_track(source,dest,pairs,sectors,expected_original):
    """Generic streaming primitive also tested against small synthetic fixtures."""
    source.seek(0);original=hashlib.sha256();candidate=hashlib.sha256();inverse=hashlib.sha256();seen=set()
    with exclusive(dest) as out:
        for lba in range(sectors):
            old=source.read(p.RAW);need(len(old)==p.RAW,'Original track length')
            original.update(old)
            if lba in pairs:
                before,new=pairs[lba];need(old==before,'Original changed-sector preimage');seen.add(lba)
            else:new=old
            out.write(new);candidate.update(new);inverse.update(pairs[lba][0] if lba in pairs else new)
        need(not source.read(1),'Original track has trailing bytes')
        out.flush();os.fsync(out.fileno())
    need(seen==set(pairs),'All changed sectors emitted')
    need(original.hexdigest()==inverse.hexdigest()==expected_original,'Original/inverse full SHA')
    return candidate.hexdigest()

def verify_track(source,dest,pairs,sectors,expected_original,expected_output,last_sha):
    source.seek(0);original=hashlib.sha256();actual=hashlib.sha256();inverse=hashlib.sha256();changed=[]
    with p.regular(dest) as output:
        for lba in range(sectors):
            old,new=source.read(p.RAW),output.read(p.RAW)
            need(len(old)==len(new)==p.RAW,'Verification sector length')
            original.update(old);actual.update(new)
            if old!=new:
                need(lba in pairs and (old,new)==pairs[lba],'Unexpected output sector change');changed.append(lba)
                inverse.update(pairs[lba][0])
            else:
                need(lba not in pairs,'Missing output sector change');inverse.update(new)
            if lba==sectors-1:need(p.sha(new)==last_sha,'Final data sector unchanged')
        need(not source.read(1) and not output.read(1),'Verification trailing bytes')
    need(changed==sorted(pairs),'Exact output change set')
    need(original.hexdigest()==inverse.hexdigest()==expected_original,'Reread inverse/original full SHA')
    need(actual.hexdigest()==expected_output,'Reread output full SHA')
    return {'changed_sector_count':len(changed),'inverse_restoration_sha256':inverse.hexdigest(),
            'output_sha256':actual.hexdigest(),'whole_output_reread':True}

def copy_verified(source,dest,expected):
    source.seek(0);h=hashlib.sha256()
    with exclusive(dest) as output:
        for block in iter(lambda:source.read(1048576),b''):output.write(block);h.update(block)
        output.flush();os.fsync(output.fileno())
    need(h.hexdigest()==expected,'Copied original SHA')
    with p.regular(dest) as output:need(p.hashfile(output)==expected,'Copied file reread SHA')

def apply(track1,track2,cue,core_dir,plan_path,expected_plan_sha,expected_build_sha,output,narration=False,stage_title=False,map_cutin=False,title_character=False,title_fade=False,title_exit=False):
    paths=[Path(os.path.abspath(x)) for x in (track1,track2,cue)]
    need(len(set(paths))==3,'Distinct original files')
    plan_bytes=p.read_regular_bytes(plan_path);need(p.sha(plan_bytes)==expected_plan_sha,'Reviewed plan SHA')
    reviewed=json.loads(plan_bytes)
    artifact_paths=[core_dir/x for x in ['BUILD.json','CORE.bin','WRAP.EXE']+(['TITLE_BOOT.bin','TITLE_MAP_EFF.bin']if stage_title else [])+(['TARGET_MAP_EFF.bin']if map_cutin else [])]
    protected=[*paths,Path(plan_path),*artifact_paths]
    before={str(x):stable_record(x) for x in protected}
    report,pairs=p._prepare_media(*paths,core_dir,expected_build_sha,narration,stage_title,map_cutin,title_character,title_fade,title_exit)
    need(normalized(report)==reviewed,'Current generated plan differs from reviewed plan')
    verify_sector_pairs(report,pairs)
    need(all(stable_record(x)==before[str(x)]for x in protected),'Inputs changed during preparation')
    cue_bytes=p.read_regular_bytes(paths[2]);names=re.findall(rb'^FILE "([^"\r\n]+)" BINARY\s*$',cue_bytes,re.M)
    need(names==[paths[0].name.encode(),paths[1].name.encode()],'CUE must name exactly supplied tracks')
    need(len({x.name for x in paths}|{'MANIFEST.json','PLAN.json'})==5,'Output filenames must not collide')
    out=fresh_directory(output)
    with ExitStack() as stack:
        f,a,c=[stack.enter_context(p.regular(x))for x in paths]
        fps=[p.fingerprint(x)for x in (f,a,c)]
        need([p.hashfile(x)for x in(f,a,c)]==[p.TRACK1_SHA,p.TRACK2_SHA,p.CUE_SHA],'Original full hashes immediately before write')
        candidate=write_track(f,out/paths[0].name,pairs,report['track1_sectors'],p.TRACK1_SHA)
        verified=verify_track(f,out/paths[0].name,pairs,report['track1_sectors'],p.TRACK1_SHA,candidate,report['preserved_last_data_sector_sha256'])
        copy_verified(a,out/paths[1].name,p.TRACK2_SHA);copy_verified(c,out/paths[2].name,p.CUE_SHA)
        need([p.fingerprint(x)for x in(f,a,c)]==fps,'Original input stats changed')
        need([p.hashfile(x)for x in(f,a,c)]==[p.TRACK1_SHA,p.TRACK2_SHA,p.CUE_SHA],'Original full hashes after output')
    need(all(stable_record(x)==before[str(x)]for x in protected),'Protected original/artifact changed')
    manifest={'schema':'ex-new-media-v1','build_sha256':expected_build_sha,'plan_sha256':expected_plan_sha,
              'original_track1_sha256':p.TRACK1_SHA,'track1':paths[0].name,
              'track2':paths[1].name,'track2_sha256':p.TRACK2_SHA,'cue':paths[2].name,'cue_sha256':p.CUE_SHA,
              'verification':verified,'originals_unchanged':True,'runtime_verified':False,'chd_generated':False,
              'narration':narration,'stage_title':stage_title,'map_cutin':map_cutin,'title_character':title_character,'title_fade':title_fade,'title_exit':title_exit,'changed_sectors':report['changed_sectors']}
    with exclusive(out/'PLAN.json')as f:f.write(plan_bytes)
    encoded=(json.dumps(manifest,indent=2,sort_keys=True)+'\n').encode()
    with exclusive(out/'MANIFEST.json')as f:f.write(encoded);f.flush();os.fsync(f.fileno())
    need(p.read_regular_bytes(out/'MANIFEST.json')==encoded and p.read_regular_bytes(out/'PLAN.json')==plan_bytes,'Manifest/plan reread')
    return manifest

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ['track1','track2','cue','core-dir','plan','output']:
        parser.add_argument('--'+flag,type=Path,required=True)
    parser.add_argument('--expected-plan-sha256',required=True);parser.add_argument('--expected-build-sha256',required=True)
    parser.add_argument('--narration',action='store_true');parser.add_argument('--stage-title',action='store_true');parser.add_argument('--map-cutin',action='store_true');parser.add_argument('--title-character',action='store_true');parser.add_argument('--title-fade',action='store_true');parser.add_argument('--title-exit',action='store_true')
    x=parser.parse_args()
    print(json.dumps(apply(x.track1,x.track2,x.cue,x.core_dir,x.plan,x.expected_plan_sha256,x.expected_build_sha256,x.output,x.narration,x.stage_title,x.map_cutin,x.title_character,x.title_fade,x.title_exit),indent=2))
