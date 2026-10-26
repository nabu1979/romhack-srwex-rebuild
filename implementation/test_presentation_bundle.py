# SPDX-License-Identifier: MIT
"""Read-only original-identity composition checks; no media writes."""
import argparse,hashlib
from pathlib import Path
import presentation_bundle as p

def run(boot,eff):
 oldb,olde,oldfacts=p.prepare(boot,eff,map_cutin=True)
 b,e,f=p.prepare(boot,eff,map_cutin=True,title_character=True,title_fade=True)
 assert len(b)==len(boot) and len(e)==len(eff)
 assert {i for i,(x,y) in enumerate(zip(oldb,b)) if x!=y}=={0x1495,0x14a7}
 assert {i for i,(x,y) in enumerate(zip(olde,e)) if x!=y}=={0x184c,0x1a59,0x1c33}
 assert f['title_character']['removed_global_palette_coefficient_preserved']
 assert f['title_fade']['full_title_caller_linkage_verified']
 assert hashlib.sha256(b).hexdigest()=='001ca6cada1fab0c6ee813a3f6aeda5f0221568060e42bf4faf46548bfc5ca01'
 assert hashlib.sha256(e).hexdigest()=='bcfc1a96ad3f18fb52a355ad617fa6855ed29272b3bd976ac9bb3443f226548c'
 x,y,g=p.prepare(boot,eff,map_cutin=True,title_character=True,title_fade=True,title_exit=True)
 assert {i for i,(u,v) in enumerate(zip(b,x)) if u!=v}=={0x14a5,0x14a6,0x14a7}
 assert {i for i,(u,v) in enumerate(zip(e,y)) if u!=v}=={0x184a,0x184b,0x184c}
 assert x[0x1493:0x1496]==b[0x1493:0x1496] # entry fade unchanged
 assert x[0x14a5:0x14a8]==y[0x184a:0x184d]==bytes([3,2,0])
 assert y[0x19e1:0x19ea]==e[0x19e1:0x19ea] # original cleanup handshake
 # Also compose no-blackout without shortened entry fade.
 xx,yy,_=p.prepare(boot,eff,map_cutin=True,title_character=True,title_exit=True)
 assert xx[0x1493:0x1496]==boot[0x1493:0x1496]
 assert xx[0x14a5:0x14a8]==yy[0x184a:0x184d]==bytes([3,2,0])
 for bad in (boot[:-1],bytes(len(boot))):
  try:p.prepare(bad,eff,map_cutin=True,title_character=True,title_fade=True)
  except ValueError:pass
  else:raise AssertionError('Invalid original admitted')
 print('PASS sparse composition, original identity, unchanged v2 deltas; no game execution')
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--boot',type=Path,required=True);a.add_argument('--map-eff',type=Path,required=True);x=a.parse_args();run(x.boot.read_bytes(),x.map_eff.read_bytes())
