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
 for bad in (boot[:-1],bytes(len(boot))):
  try:p.prepare(bad,eff,map_cutin=True,title_character=True,title_fade=True)
  except ValueError:pass
  else:raise AssertionError('Invalid original admitted')
 print('PASS sparse composition, original identity, unchanged v2 deltas; no game execution')
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--boot',type=Path,required=True);a.add_argument('--map-eff',type=Path,required=True);x=a.parse_args();run(x.boot.read_bytes(),x.map_eff.read_bytes())
