# SPDX-License-Identifier: MIT
"""EX title-linked fade speed recipe, original inputs only.
No English sprite suppression, image decoding or media writer. Native caller/endpoint checks are static evidence, not runtime proof.
"""
import hashlib,struct
BOOT_SHA='9cdc5cd2a63540d62a8f9c2edaa837eea6e06fb30580777a989f393f1e106f7b'
EFF_SHA='b83aeb37ff42f80e39d09985eab75e4ed26b2032c2ea071a5cd8124448dfa982'
SITES=(('boot',0x80010c95-0x8000f800,0x46),('boot',0x80010ca7-0x8000f800,0x46),('eff',0x184c,0x47))
GATES={0x8011b1a8:0x800d3050,0x8011b1ac:0x800d3244,
 0x800d319c:0x90440001,0x800d31cc:0xa4c20002,
 0x800d3324:0x90430001,0x800d3330:0x00431021,0x800d333c:0x2c420100}
def need(ok,why):
 if not ok:raise ValueError(why)
def sha(data):return hashlib.sha256(data).hexdigest()
def ramp(step,kind):
 need(step in (16,64),'Only reviewed step values');v=256 if kind==0x46 else 0;values=[]
 while (v>0 if kind==0x46 else v<256):
  v=max(0,v-step)if kind==0x46 else min(256,v+step);values.append(v)
 return values
def plan(boot,eff):
 need(sha(boot)==BOOT_SHA and sha(eff)==EFF_SHA,'Original EX inputs only')
 for pc,word in GATES.items():need(struct.unpack_from('<I',boot,pc-0x8000f800)[0]==word,'Native fade gate '+hex(pc))
 need(boot[0x80010c98-0x8000f800:0x80010c9d-0x8000f800]==bytes((0x81,3,0,0x3f,0)),'Adjacent queued effect63')
 need(eff[0x1840:0x184e]==bytes((0x69,0x14,0x81,0x1f,0x62,1,0x6a,0x15,0x69,0,0x70,0x47,16,8)),'Title native completion handshake')
 # Native 81/01 consumes queued effect ID; case5 adds the returned low
 # offset to the live operand before reading a signed16 relative target.
 for pc,word in {0x8009dac0:0x94820006,0x8009db30:0x00051040,0x8009db34:0x34425001}.items():
  need(struct.unpack_from('<I',boot,pc-0x8000f800)[0]==word,'Queue dispatcher gate')
 for repeat in (0,1):
  entry=0x32+4*0x3f+2*repeat
  need(entry+struct.unpack_from('<h',eff,entry)[0]==0x751,'Title queue entry')
 need(eff[0x751]==6 and 0x752+struct.unpack_from('<i',eff,0x752)[0]==0x179a,'Title prelude call')
 for i in range(7):
  entry=0x179e+2*i;target=entry+struct.unpack_from('<h',eff,entry)[0]
  need(target==0x17ac+13*i,'Title setup switch')
  if i<6:
   branch=target+10
   need(eff[branch]==3 and branch+1+struct.unpack_from('<h',eff,branch+1)[0]==0x1804,'Title setup join')
 need(eff[0x1804:0x1806]==bytes((0x7b,2)),'Title common setup')
 for branch in (0x182a,0x182f):
  need(eff[branch]==3 and branch+1+struct.unpack_from('<h',eff,branch+1)[0]==0x1834,'Title route join')
 need(eff[0x1834:0x1836]==bytes((0x76,0)),'Title child invocation')
 sources={'boot':boot,'eff':eff};patches=[]
 for name,off,kind in SITES:
  need(sources[name][off-2:off+1]==bytes((0x70,kind,16)),'Exact fade opcode/operand')
  patches.append((name,off,16,64))
 return patches,{'schema':'ex-title-fade-candidate-v1','original_step':16,'candidate_step':64,
 'ramp_updates_only':{'original':16,'candidate':4},'setup_cleanup_unchanged':True,
 'native_flags_and_signal_handshake_unchanged':True,'english_suppression':False,
 'full_title_caller_linkage_verified':True,'runtime_verified':False,'integrated':False}
def transformed_copy(boot,eff):
 patches,report=plan(boot,eff);out={'boot':bytearray(boot),'eff':bytearray(eff)}
 for name,off,old,new in patches:need(out[name][off]==old,'Preimage');out[name][off]=new
 for name,old in [('boot',boot),('eff',eff)]:need({i for i,(a,b)in enumerate(zip(old,out[name]))if a!=b}=={p[1]for p in patches if p[0]==name},'Exact changed offsets')
 return bytes(out['boot']),bytes(out['eff']),report
