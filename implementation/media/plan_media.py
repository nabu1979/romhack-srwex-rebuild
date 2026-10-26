"""EX-only read-only media plan and shared internal sector preparation.
CLI emits aggregate JSON only; apply_media uses the same checked generator.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,re,stat,struct
import sector_math as s
TRACK1_SHA='8f4eee388ef4ef00848ad27990d11f60bc5cdfb4221571a49cbc083ac706a78c'
TRACK2_SHA='2fbf5a94ffc8b475741529c4a95d580c937ca37db31db227e0d6c7a917a1e95f'
CUE_SHA='8d13663ab35ce9703d0969d9d260e28eb414fcbd6fc479f76c7259de900b4ded'
BOOT_SHA='9cdc5cd2a63540d62a8f9c2edaa837eea6e06fb30580777a989f393f1e106f7b'
DATA_SECTORS=232634;VOLUME=246284;AUDIO_START=232784
FREE_BEGIN=232484;FREE_END=232633 # final parity exception remains byte-identical
RAW,DATA=2352,2048
MEDIA_BOOT_NAME='SRWEXMOD.EXE' # Unique DuckStation serial; local build artifact remains WRAP.EXE
need=s.need

def sha(b):return hashlib.sha256(b).hexdigest()
def regular(p):
 p=Path(os.path.abspath(p));need(p.resolve()==p,'Unaliased input');fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW);need(stat.S_ISREG(os.fstat(fd).st_mode),'Regular input');return os.fdopen(fd,'rb')
def fingerprint(f):
 x=os.fstat(f.fileno());return x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns
def hashfile(f):
 f.seek(0);h=hashlib.sha256()
 for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
def bi(n,w=4):return n.to_bytes(w,'little')+n.to_bytes(w,'big')
def readsector(f,l):
 need(0<=l<DATA_SECTORS,'Data-sector range');f.seek(l*RAW);b=f.read(RAW);need(len(b)==RAW,'Sector length');return b
def readfile(f,row):
 need(row['size']<=4*1024*1024,'Small file limit');return b''.join(s.validate_sector(readsector(f,l),l)for l in range(row['lba'],row['lba']+(row['size']+DATA-1)//DATA))[:row['size']]
def inventory(f):
 p=s.validate_sector(readsector(f,16),16);need(p[:7]==b'\x01CD001\x01' and p[40:72].rstrip()==b'SLPS_02529','EX volume')
 need(s.both(p,80,4)==VOLUME and s.both(p,128,2)==DATA,'EX volume geometry')
 root=s.record(p[156:156+p[156]]);need((root['lba'],root['size'])==(22,2048),'Root geometry')
 term=s.validate_sector(readsector(f,17),17);need(term[:7]==b'\xffCD001\x01','Terminator')
 found={};seen=set()
 def walk(r,prefix):
  key=r['lba'],r['size'];need(key not in seen and len(seen)<32,'Directory cycle');seen.add(key)
  for x in s.directory_records(readfile(f,r)):
   if x['id']in(b'\0',b'\1'):continue
   n=prefix+x['id'].decode('ascii').removesuffix(';1');need(n not in found,'Unique owner')
   need(x['lba']+(x['size']+DATA-1)//DATA<=VOLUME,'Volume extent')
   found[n]={k:x[k]for k in ('lba','size','directory')}
   if x['directory']:walk(x,n+'/')
 walk(root,'');need(len(found)==25 and 'SLPS_025.29'in found and 'EX/E_SCE.BIN'in found,'EX original inventory');return found

def root_edit(data,extents,system_size):
 rows=[];at=0
 while at<len(data)and data[at]:
  n=data[at];row=data[at:at+n];s.record(row);rows.append(row);at+=n
 need(not any(data[at:])and len(rows)>=2,'Root zero spare')
 original={r[33:33+r[32]]:r for r in rows[2:]};need(len(original)==len(rows)-2,'Root unique names')
 need(list(original)==sorted(original),'Original sorted names')
 system=original[b'SYSTEM.CNF;1'];new=dict(original);new[b'SYSTEM.CNF;1']=system[:10]+bi(system_size)+system[18:]
 for name,(lba,size)in extents.items():
  need(name in (MEDIA_BOOT_NAME,'SKIP.BIN'),'Reviewed new ISO8.3 identity')
  ident=(name+';1').encode();need(ident not in new,'New identity must not exist')
  length=33+len(ident)+(len(ident)%2==0);r=bytearray(length);r[0]=length;r[2:10]=bi(lba);r[10:18]=bi(size);r[18:25]=system[18:25];r[28:32]=bi(1,2);r[32]=len(ident);r[33:33+len(ident)]=ident;new[ident]=bytes(r)
 packed=b''.join(rows[:2]+[new[k]for k in sorted(new)]);need(len(packed)<=2048,'Root capacity')
 for name,row in original.items():
  need(new[name]==(row[:10]+bi(system_size)+row[18:]if name==b'SYSTEM.CNF;1'else row),'Root original row preserved')
 return packed.ljust(2048,b'\0'),len(packed)

def directory_size_edit(data,ident,lba,old_size,new_size):
 need(new_size>old_size and (new_size+DATA-1)//DATA==(old_size+DATA-1)//DATA,'Same allocated sectors')
 s.directory_records(data);out=bytearray(data);pos=0;hits=[]
 while pos<len(data):
  size=data[pos]
  if not size:pos=min((pos//DATA+1)*DATA,len(data));continue
  row=s.record(data[pos:pos+size])
  if row['id']==ident:
   need(not row['directory'] and row['lba']==lba and row['size']==old_size,'Exact original directory record')
   hits.append(pos);out[pos+10:pos+18]=bi(new_size)
  pos+=size
 need(len(hits)==1,'Unique target directory record')
 at=hits[0];need(out[:at+10]==data[:at+10] and out[at+18:]==data[at+18:],'Only directory size changed')
 s.directory_records(out);return bytes(out)

def file_sector_payloads(f,row,old,new):
 need(len(old)==row['size'] and len(new)>=len(old),'Original file size')
 need((len(old)+DATA-1)//DATA==(len(new)+DATA-1)//DATA,'Preserve original file allocation')
 out={}
 for i in range((len(old)+DATA-1)//DATA):
  lba=row['lba']+i;payload=s.validate_sector(readsector(f,lba),lba)
  old_chunk=old[i*DATA:(i+1)*DATA];chunk=new[i*DATA:(i+1)*DATA]
  need(payload[:len(old_chunk)]==old_chunk,'Original sector file bytes')
  if len(new)>len(old) and i==(len(old)-1)//DATA:need(not any(payload[len(old_chunk):]),'Original file tail padding zero')
  changed=chunk+payload[len(chunk):]
  if changed!=payload:out[lba]=changed
 return out

def read_regular_bytes(path):
 with regular(path)as f:
  before=fingerprint(f);data=f.read();need(fingerprint(f)==before,"Input changed while reading");return data

def _prepare_media(track1,track2,cue,core_dir,expected_build_sha,narration=False,stage_title=False,map_cutin=False,title_character=False,title_fade=False,title_exit=False):
 report_bytes=read_regular_bytes(core_dir/'BUILD.json');need(sha(report_bytes)==expected_build_sha,'Reviewed BUILD hash')
 build=json.loads(report_bytes);core=read_regular_bytes(core_dir/'CORE.bin');wrapper=read_regular_bytes(core_dir/'WRAP.EXE')
 need(build['boot_sha256']==BOOT_SHA and build['whole_core_layout_reviewed']is True,'Reviewed EX core')
 need(len(core)==65536 and sha(core)==build['core_sha256']and len(wrapper)==38912 and sha(wrapper)==build['wrapper_sha256'],'Reviewed artifacts')
 expected_target=BOOT_SHA
 need(b'cdrom:\\SLPS_025.29;1\0'in wrapper and b'cdrom:\\SKIP.BIN;1\0'in wrapper,'Wrapper filenames')
 extents={MEDIA_BOOT_NAME:(FREE_BEGIN,len(wrapper)),'SKIP.BIN':(FREE_BEGIN+19,len(core))};end=FREE_BEGIN+19+32;need(end<=FREE_END,'Data tail capacity')
 with regular(track1)as f,regular(track2)as a,regular(cue)as c:
  before=[fingerprint(x)for x in(f,a,c)]
  need(before[0][2]==547155168 and hashfile(f)==TRACK1_SHA,'Track1 full identity');need(before[1][2]==32104800 and hashfile(a)==TRACK2_SHA,'Track2 full identity');need(hashfile(c)==CUE_SHA,'CUE identity')
  entries=inventory(f);boot=readfile(f,entries['SLPS_025.29']);need(sha(boot)==BOOT_SHA,'BOOT unchanged')
  owners=[('system/descriptors/path_tables/root',0,23)]+[(n,r['lba'],r['lba']+(r['size']+DATA-1)//DATA)for n,r in entries.items()]
  need(all(end<=lo or hi<=FREE_BEGIN for _,lo,hi in owners),'New sectors do not alias original extent')
  system=readfile(f,entries['SYSTEM.CNF']);need(system.count(b'SLPS_025.29')==1 and system.count(b'BOOT=')==1,'Single BOOT')
  new_system=system.replace(b'SLPS_025.29',MEDIA_BOOT_NAME.encode(),1);need(len(new_system)<=DATA,'SYSTEM size')
  root,used=root_edit(s.validate_sector(readsector(f,22),22),extents,len(new_system))
  payloads={22:root,entries['SYSTEM.CNF']['lba']:new_system.ljust(DATA,b'\0')}
  for name,blob in [(MEDIA_BOOT_NAME,wrapper),('SKIP.BIN',core)]:
   start,size=extents[name]
   for i in range((size+DATA-1)//DATA):payloads[start+i]=blob[i*DATA:(i+1)*DATA].ljust(DATA,b'\0')
  title_scope=None;cutin_scope=None;map_target=None;map_size_changed=False
  if stage_title or map_cutin or title_character or title_fade or title_exit:
   original_eff=readfile(f,entries['EX/MAP_EFF.BIN'])
   p=Path(__file__).resolve().parents[1]/'presentation_bundle.py';spec=importlib.util.spec_from_file_location('ex_media_presentation_bundle',p);t=importlib.util.module_from_spec(spec);spec.loader.exec_module(t)
   new_boot,new_eff,presentation_scope=t.prepare(boot,original_eff,stage_title=stage_title,map_cutin=map_cutin,title_character=title_character,title_fade=title_fade,title_exit=title_exit)
   expected_target=sha(new_boot);title_scope=presentation_scope.get('stage_title');cutin_scope=presentation_scope.get('map_cutin')
   need(build.get('presentation')==presentation_scope,'Reviewed presentation composition')
   need(build['loader_contract']['target_sha256']==expected_target,'Wrapper reviewed BOOT contract')
   need(read_regular_bytes(core_dir/'TITLE_BOOT.bin')==new_boot and read_regular_bytes(core_dir/'TARGET_MAP_EFF.bin')==new_eff,'Exact reviewed final presentation artifacts')
   need(build.get('target_map_effect_sha256')==sha(new_eff),'Reviewed final MAP contract')
   for lba,payload in file_sector_payloads(f,entries['SLPS_025.29'],boot,new_boot).items():
    need(lba not in payloads,'No BOOT media patch collision');payloads[lba]=payload
   map_size_changed=len(original_eff)!=len(new_eff)
   if map_size_changed:
    row=entries['EX'];old_dir=readfile(f,row);new_dir=directory_size_edit(old_dir,b'MAP_EFF.BIN;1',entries['EX/MAP_EFF.BIN']['lba'],len(original_eff),len(new_eff))
    for lba,payload in file_sector_payloads(f,row,old_dir,new_dir).items():
     need(lba not in payloads,'No EX directory patch collision');payloads[lba]=payload
   for lba,payload in file_sector_payloads(f,entries['EX/MAP_EFF.BIN'],original_eff,new_eff).items():
    need(lba not in payloads,'No MAP patch collision');payloads[lba]=payload
   map_target={'sha256':sha(new_eff),'size':len(new_eff),'lba':entries['EX/MAP_EFF.BIN']['lba'],'same_sector_allocation':True}
  need(build['loader_contract']['target_sha256']==expected_target,'Final wrapper BOOT contract')
  scenario_scope=None
  if narration:
   p=Path(__file__).resolve().parents[2]/'analysis/presentation/prologue_plan.py';spec=importlib.util.spec_from_file_location('ex_prologue_plan',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
   row=entries['EX/E_SCE.BIN'];old=readfile(f,row);new=m.transformed_copy(old);scenario_scope=m.plan(old)
   for i in range((len(old)+DATA-1)//DATA):
    if old[i*DATA:(i+1)*DATA]!=new[i*DATA:(i+1)*DATA]:
     lba=row['lba']+i;need(lba not in payloads,'No scenario media patch collision');payload=s.validate_sector(readsector(f,lba),lba);chunk=new[i*DATA:(i+1)*DATA];payloads[lba]=chunk+payload[len(chunk):]
  changed=[];sector_pairs={};last=sha(readsector(f,FREE_END));ends={l+(z+DATA-1)//DATA-1 for l,z in extents.values()}
  for lba,payload in sorted(payloads.items()):
   old=readsector(f,lba);new=bytearray(old)
   if FREE_BEGIN<=lba<end:
    need(old[:12]==s.SYNC and old[12:15]==s.address(lba)and old[15]==2 and not any(old[16:2072])and s.regenerated(old)==old,'Zero unowned sector with parity');mode=0x89 if lba in ends else 0x08;new[16:24]=bytes((0,0,mode,0))*2
   else:s.validate_sector(old,lba)
   new[24:2072]=payload;new=s.regenerated(new);need(new!=old,'Nonempty change');need(s.validate_sector(new,lba)==payload,'New sector validation');changed.append({'lba':lba,'before_sha256':sha(old),'after_sha256':sha(new)});sector_pairs[lba]=(old,bytes(new))
  need(FREE_END not in payloads,'Preserve final parity exception');need([fingerprint(x)for x in(f,a,c)]==before,'Original inputs unchanged')
  report={'schema':'ex-media-dry-plan-v1','boot_filename':MEDIA_BOOT_NAME,'duckstation_id':MEDIA_BOOT_NAME.replace('.',''),'executed':False,'media_written':False,'original_track1_sha256':TRACK1_SHA,'original_track2_sha256':TRACK2_SHA,'original_cue_sha256':CUE_SHA,'build_sha256':expected_build_sha,'new_extents':extents,'allocation_end_exclusive':end,'new_sector_count':51,'root_bytes_used':used,'root_bytes_spare':2048-used,'changed_sectors':changed,'preserved_last_data_sector_sha256':last,'track1_sectors':DATA_SECTORS,'track2_sectors':13650,'volume_sectors':VOLUME,'audio_index01_lba':AUDIO_START,'original_boot_unchanged':not stage_title,'target_boot_sha256':expected_target,'title_character':title_character,'title_fade':title_fade,'title_exit':title_exit,'title_scope':title_scope,'original_files_unchanged_except':['SYSTEM.CNF']+(['EX/E_SCE.BIN']if narration else [])+(['SLPS_025.29']if stage_title else [])+(['EX/MAP_EFF.BIN']if stage_title or map_cutin else [])+(['EX directory MAP_EFF.BIN size']if map_size_changed else []),'scenario_redirect_scope':scenario_scope,'originals_unchanged':True,'runtime_verified':False,'chd_generated':False}
  if map_cutin:report.update(map_cutin_scope=cutin_scope,target_map=map_target)
  return report,sector_pairs

def plan(track1,track2,cue,core_dir,expected_build_sha,narration=False,stage_title=False,map_cutin=False,title_character=False,title_fade=False,title_exit=False):
 return _prepare_media(track1,track2,cue,core_dir,expected_build_sha,narration,stage_title,map_cutin,title_character,title_fade,title_exit)[0]

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--track1',type=Path,required=True);p.add_argument('--track2',type=Path,required=True);p.add_argument('--cue',type=Path,required=True);p.add_argument('--core-dir',type=Path,required=True);p.add_argument('--expected-build-sha256',required=True);p.add_argument('--narration',action='store_true');p.add_argument('--stage-title',action='store_true');p.add_argument('--map-cutin',action='store_true');p.add_argument('--title-character',action='store_true');p.add_argument('--title-fade',action='store_true');p.add_argument('--title-exit',action='store_true');x=p.parse_args();print(json.dumps(plan(x.track1,x.track2,x.cue,x.core_dir,x.expected_build_sha256,x.narration,x.stage_title,x.map_cutin,x.title_character,x.title_fade,x.title_exit),indent=2))
