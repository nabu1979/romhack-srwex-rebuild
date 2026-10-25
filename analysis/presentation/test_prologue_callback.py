"""Synthetic emitted-code checks only; no emulator/game execution."""
import importlib.util,sys,json
from pathlib import Path
sys.dont_write_bytecode=True
from prologue_callback import generate
MODEL=Path(__file__).resolve().parents[3]/'srw-chd-20261024/analysis/ps1-ui/opening-telop/native-fastforward-review/mips_model.py'
s=importlib.util.spec_from_file_location('model',MODEL);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def run(held,pressed,pc,count=16,signal_at=None):
 blob,rows,labels=generate();regs=list(range(32));regs[28]=0x80133c00;regs[29]=0x801f0000;regs[31]=0x80000100
 machine=m.Machine(m.words(blob,labels['entry']),labels['entry'],regs);gp=regs[28];visual=0x801670e8;render=0x80167b28
 for a,v,w in [(gp+0x370,0,4),(gp+0x314,render,4),(gp+0x374,visual,4),(visual,count,2),(visual+0xf4,pc,4),(visual+0xa24,0,2),(visual+0xa28,0,4),(render+12,0x80180000,4),(render+20,0,4),(render+28,0,4),(0x8014d6f4,held,2),(0x8014d6f2,pressed,2)]:machine.put(a,v,w)
 calls={};passcount=0
 known={0x800fecb0,0x80062858,0x800e3f30,0x800e390c,0x800e36b0,0x800e3a2c,0x80103448,0x800e7e3c,0x80103488}
 for _ in range(15000):
  if machine.pc==regs[31]:break
  if machine.pc in known:
   addr=machine.pc;calls[addr]=calls.get(addr,0)+1
   if addr==0x800e3a2c:
    passcount+=1
    if signal_at==passcount:machine.put(visual+0xa28,1)
   machine.pc=machine.r[31];machine.next_pc=machine.pc+4
  else:machine.step()
 else:raise ValueError('unbounded callback')
 for reg in [16,17,18,28,29,31]:
  if machine.r[reg]!=regs[reg]:raise ValueError('callee saved mismatch')
 if machine.load_hazards:raise ValueError('load hazard')
 return passcount,calls
cases=0
for pc in [0x8016b397,0x8016b488,0x8016b10f]:
 for held,pressed,expected in [(0,0,1),(8,0,6),(8|0x20,0,1),(8,0x800,1),(8,0x20,1)]:
  n,c=run(held,pressed,pc);assert n==expected,(pc,n,expected);assert c[0x800e7e3c]==1;cases+=1
 for stop in [1,2,5]:assert run(8,0,pc,signal_at=stop)[0]==stop;cases+=1
assert run(8,0,0x8016b399)[0]==1;cases+=1
assert run(8,0,0x8016b397,count=15)[0]==1;cases+=1
print(json.dumps({'synthetic_cases':cases,'passed':True,'emitted_bytes':len(generate()[0]),'game_runtime':False}))
