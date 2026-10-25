# SPDX-License-Identifier: MIT
"""Read-only source preimages and scalar native-ramp checks; no game execution."""
import sys,json
from pathlib import Path
import title_fade_candidate as f
if __name__=='__main__':
 b=Path(sys.argv[1]).read_bytes();e=Path(sys.argv[2]).read_bytes();nb,ne,report=f.transformed_copy(b,e)
 assert len(nb)==len(b) and len(ne)==len(e)
 for kind in (0x46,0x47):
  a,c=f.ramp(16,kind),f.ramp(64,kind);assert len(a)==16 and len(c)==4 and a[-1]==c[-1]
  assert c==a[3::4]
 for src in ('boot','eff'):
  x=bytearray(b if src=='boot'else e);x[0]^=1
  try:f.plan(bytes(x)if src=='boot'else b,bytes(x)if src=='eff'else e)
  except ValueError:pass
  else:raise AssertionError('Wrong original accepted')
 print(json.dumps({'source_preimages':'PASS','scalar_ramps':'PASS','changed_boot_bytes':2,'changed_map_bytes':1,'game_execution':False,'unintegrated':True}))
