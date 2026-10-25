# SPDX-License-Identifier: MIT
"""Native draw opcode, initializer, render and scheduler gates; not game rendering."""
import importlib.util,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
import title_character_candidate as p

def check(boot,eff):
 out,facts=p.transformed_copy(boot,eff)
 path=Path(__file__).resolve().parents[2]/'implementation/loader/mips_model.py'
 spec=importlib.util.spec_from_file_location('title_char_model',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 def machine(lo,hi):return m.Machine(m.words(boot[lo-0x8000f800:hi-0x8000f800],lo),lo,[0]*32)
 def run(vm,ends):
  for _ in range(200):
   if vm.pc in ends:return vm.pc
   vm.step()
  raise AssertionError('No bounded exit')
 cases=0
 for initial in(0,1,2,3,0x100001,0xffffffff):
  for lo,hi,after in [(0x80059514,0x8005952c,initial|2),(0x8005952c,0x80059544,initial&~2)]:
   vm=machine(lo,hi);vm.r[4]=0x80180000;vm.r[5]=0x801c1a59;vm.r[31]=0x80000100;vm.put(vm.r[4],initial)
   run(vm,{vm.r[31]});assert vm.get(vm.r[4])==after and vm.r[2]==0x801c1a5a
   assert set(vm.memory)==set(range(vm.r[4],vm.r[4]+4));assert not vm.load_hazards;cases+=1
 for desc in(0xc051,0xc151):
  for initial in(0,3,0xffffffff):
   vm=machine(0x800583c8,0x80058420);vm.r[4]=0x80180000;vm.r[5]=desc;vm.put(vm.r[4],initial)
   run(vm,{0x80058420});assert vm.r[2]&3==1;assert not vm.load_hazards;cases+=1
 for flags in(0,1,2,3,0x100001,0x100003):
  vm=machine(0x80055a94,0x80055aac);vm.r[14]=0x80180000;vm.put(vm.r[14],flags)
  dest=run(vm,{0x80055aac,0x80056bec});assert(dest==0x80055aac)==(flags&3==3);cases+=1
  vm=machine(0x80055854,0x80055868);vm.r[17]=0x80180000;vm.put(vm.r[17],flags)
  dest=run(vm,{0x80055868,0x80055984});assert(dest==0x80055868)==bool(flags&1);cases+=1
 assert out[0x1917:0x197b]==eff[0x1917:0x197b] and out[0x198e:0x1990]==eff[0x198e:0x1990]
 for n,b in [('boot',boot),('eff',eff)]:
  changed=bytearray(b);changed[0]^=1
  try:p.plan(bytes(changed)if n=='boot'else boot,bytes(changed)if n=='eff'else eff)
  except ValueError:pass
  else:raise AssertionError('Altered original accepted')
 return dict(facts,native_mips_cases=cases,changed_map_bytes=2,source_checks='PASS')
if __name__=='__main__':print(json.dumps(check(Path(sys.argv[1]).read_bytes(),Path(sys.argv[2]).read_bytes()),indent=2))
