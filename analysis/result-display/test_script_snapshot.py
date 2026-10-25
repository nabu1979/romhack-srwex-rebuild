# SPDX-License-Identifier: MIT
"""Bounded synthetic MIPS checks for owned CPU-script snapshot validation."""
import importlib.util
from pathlib import Path
from collections import defaultdict
import capture_component as c
p=Path(__file__).resolve().parents[1]/'music-cache/mips_model.py'
s=importlib.util.spec_from_file_location('ex_snapshot_model',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
bank=bytes((i*19+7)&255 for i in range(c.BANK_BYTES));x=c.emit(**c.reference_spec(bank));END=0x8ffffff0

def run(entry='roots_valid',mutation=None,changes=()):
 q=m.Machine(m.words(x['code'],c.CODE),x['entries'][entry],[0]*32);q.memory=defaultdict(int);q.r[29]=0x801ff000;q.r[31]=END
 for off,v in [(c.EPOCH,5),(c.AUTH,1),(c.CAPTURED,1),(c.CAPTURE_EPOCH,5),(c.BASE,c.BANK),(c.RENDER_BASE,c.SCRIPT_COPY),(c.RENDER_EPOCH,5)]:q.put(c.STATE+off,v)
 for i,v in enumerate(x['code']):q.put(c.CODE+i,v,1)
 for i,v in enumerate(bank):q.put(c.SCRIPT_COPY+i,v,1)
 if mutation is not None:q.put(c.SCRIPT_COPY+mutation,q.get(c.SCRIPT_COPY+mutation,1)^1,1)
 for off,v in changes:q.put(c.STATE+off,v)
 # Original staging is deliberately not the original script anymore.
 for i in range(128):q.put(c.BANK+i,0xaa,1)
 limit=7000000
 while q.pc!=END and limit:q.step();limit-=1
 assert limit and not q.load_hazards and q.r[29]==0x801ff000
 return q.r[2]
assert run()==1 and run('bank_valid')==1
for off,v in [(c.AUTH,0),(c.CAPTURED,0),(c.EPOCH,0),(c.RENDER_EPOCH,4),(c.CAPTURE_EPOCH,4),(c.RENDER_BASE,c.BANK),(c.RENDER_BASE,c.SCRIPT_COPY+4)]:assert run(changes=[(off,v)])==0
assert run(mutation=0x133a)==0
assert run('bank_valid',mutation=0x1000)==0
# Unpublished private copy validator is internal and checks exact fixed snapshot.
assert run('snapshot_valid',changes=[(c.CAPTURED,0),(c.RENDER_BASE,0)])==1
print('PASS private roots/fullCRC, reused source independence, exact private base, epoch/auth/publication rejection and snapshot corruption; synthetic only')
