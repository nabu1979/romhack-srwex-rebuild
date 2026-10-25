# SPDX-License-Identifier: MIT
"""EX-only prologue narration plan. Pure in-memory plan/transform; no media IO.
Requires private original scenario. No text, imagery, audio or game code bundled.
"""
import hashlib,struct
SCE_SHA='af282dea358ea2ad7615e9fcd6f4a9120c57f96dc32cc21c49b32560d34c6fef'
# setup, cleanup, mode, first narration clip, clip count
SCENES=((0x3881,0x38dd,11,65,7),(0x4c7ea,0x4c846,12,72,7),(0x8cf8a,0x8cfdc,13,79,6))
def need(v,m):
 if not v:raise ValueError(m)
def plan(sce):
 need(hashlib.sha256(sce).hexdigest()==SCE_SHA,'Exact original EX scenario required')
 patches=[];scenes=[]
 for start,end,mode,first,count in SCENES:
  need(sce[start:start+6]==bytes((0xa2,0,mode,1,0xa2,1)),'Scope setup')
  poll=start+6;table=start+18
  need(sce[poll:poll+5]==bytes((0x0a,1,0,0xa2,3)),'Original one-tick signal polling')
  need(sce[end:end+4]==bytes((0x62,4,0xa2,4)),'Original cleanup')
  targets=[table+2*i+struct.unpack_from('<h',sce,table+2*i)[0]for i in range(count+2)]
  need(targets[0]==targets[-1]==end,'Default and terminal signal cleanup')
  for i,target in enumerate(targets[1:-1]):
   need(sce[target:target+5]==bytes((0x62,0,0x7b,1,first+i)),'Exact narration request')
   need(sce[target+5]==3,'Existing return branch')
   arg=target+6
   need(arg+struct.unpack_from('<h',sce,arg)[0]==poll,'Existing return goes to same poll')
   slot=table+2*(i+1);old=struct.unpack_from('<h',sce,slot)[0];new=old+5
   need(0<=old<251 and new<256,'Single low-byte redirect')
   patches.append({'offset':slot,'before':old,'after':new,'original_voice':target,'landing':target+5,'poll':poll})
  scenes.append({'mode':mode,'setup':start,'cleanup':end,'voice_count':count,'window_sha256':hashlib.sha256(sce[start:end+4]).hexdigest()})
 return {'schema':'ex-prologue-narration-plan-v1','input_sha256':SCE_SHA,'scenes':scenes,'patches':patches,'runtime_verified':False}
def transformed_copy(sce):
 p=plan(sce);out=bytearray(sce)
 for x in p['patches']:out[x['offset']]=x['after']
 need([i for i,(a,b)in enumerate(zip(sce,out))if a!=b]==[x['offset']for x in p['patches']],'Exact twenty-byte scope')
 # Modified branches land after voice only; the original branch and cleanup survive.
 for x in p['patches']:
  need(x['offset']+struct.unpack_from('<h',out,x['offset'])[0]==x['landing'],'Redirect landing')
  need(out[x['landing']]==3,'Original return opcode')
 return bytes(out)
