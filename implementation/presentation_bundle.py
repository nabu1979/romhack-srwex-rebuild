# SPDX-License-Identifier: MIT
"""Compose independently authenticated EX presentation recipes without overlap.
Original inputs remain the authority; no assets or media IO in this helper.
"""
import importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'analysis/presentation'
def load(name):
 s=importlib.util.spec_from_file_location('ex_bundle_'+name,ROOT/(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def prepare(boot,eff,*,stage_title=True,map_cutin=False,title_character=False,title_fade=False,title_exit=False):
 if (map_cutin or title_character or title_fade or title_exit) and not stage_title:raise ValueError('Title basis required')
 out={'boot':bytearray(boot),'eff':bytearray(eff)};original={'boot':boot,'eff':eff};owners={'boot':{},'eff':{}};facts={};sources=[]
 def merge(name,candidate,owner):
  old=original[name]
  if len(candidate)!=len(old):raise ValueError('No appended presentation payload')
  for i,(a,b) in enumerate(zip(old,candidate)):
   if a==b:continue
   if i in owners[name] or out[name][i]!=a:raise ValueError('Presentation overlap '+owner+' '+name+' '+hex(i))
   out[name][i]=b;owners[name][i]=owner
 def use(name):sources.append('analysis/presentation/'+name+'.py');return load(name)
 if stage_title:
  a,b,facts['stage_title']=use('stage_title_plan').transformed_copy(boot,eff);merge('boot',a,'stage_title');merge('eff',b,'stage_title')
 if map_cutin:
  b,facts['map_cutin']=use('map_cutin_plan').transformed_copy(boot,eff);merge('eff',b,'map_cutin')
 if title_character:
  b,facts['title_character']=use('title_character_candidate').transformed_copy(boot,eff)
  if facts['title_character'].get('integration_blocked_reason') or not facts['title_character'].get('removed_global_palette_coefficient_preserved'):raise ValueError('Title character side-effect review incomplete')
  merge('eff',b,'title_character')
 if title_fade:
  a,b,facts['title_fade']=use('title_fade_candidate').transformed_copy(boot,eff)
  if not facts['title_fade'].get('full_title_caller_linkage_verified'):raise ValueError('Title fade caller review incomplete')
  merge('boot',a,'title_fade');merge('eff',b,'title_fade')
 if title_exit:
  a,b,facts['title_exit']=use('title_exit_plan').transformed_copy(boot,eff)
  # Only the two authenticated title-exit operands overlap the old fade-speed recipe.
  overrides={'boot':{0x80010CA7-0x80010000+0x800},'eff':{0x184C}}
  for name,candidate in [('boot',a),('eff',b)]:
   for i,(before,after) in enumerate(zip(original[name],candidate)):
    if before==after:continue
    if i in owners[name]:
     if not(title_fade and owners[name][i]=='title_fade' and i in overrides[name] and out[name][i]==64):
      raise ValueError('Unexpected title-exit overlap '+name+' '+hex(i))
     out[name][i]=before;del owners[name][i]
   merge(name,candidate,'title_exit')
 facts['changed_offsets']={k:sorted(v) for k,v in owners.items()};facts['source_paths']=sources;facts['runtime_verified']=False
 return bytes(out['boot']),bytes(out['eff']),facts
