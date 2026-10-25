# SPDX-License-Identifier: MIT
import sys
from pathlib import Path
from runtime_init import emit, DATA, CODE
sys.path.insert(0,str(Path(__file__).resolve().parent/'loader'))
from mips_model import Machine
blob,rows,labels=emit();regs=[i*7 for i in range(32)];regs[29]=0x801ff000;regs[31]=0x80000100
m=Machine({r['pc']:r['word']for r in rows},labels['init'],regs);spans=[DATA[n]for n in ('battle_receipt','display_receipt','display_state','capture_state')]
for lo,hi in spans:
    for p in range(lo-4,hi+4,4):m.put(p,0xa5a5a5a5)
calls=0
for _ in range(20000):
    if m.pc==regs[31]:break
    if m.pc==CODE['music_init'][0]:
        calls+=1;m.pc=m.r[31];m.next_pc=m.pc+4
    else:m.step()
else:raise AssertionError('Initialization did not terminate')
assert calls==1 and not m.load_hazards
for lo,hi in spans:
    assert all(m.get(p)==0 for p in range(lo,hi,4))
    assert m.get(lo-4)==m.get(hi)==0xa5a5a5a5
assert all(m.r[r]==regs[r]for r in list(range(16,24))+[28,29,30,31])
print({'private_cold_init_bytes':len(blob),'music_init_once':True,'guards_preserved':True,'game_execution':False})
