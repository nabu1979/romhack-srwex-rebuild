# SPDX-License-Identifier: MIT
"""Read private original inputs; no outputs/media; static and tiny MIPS checks."""
import argparse, importlib.util, json, sys
from pathlib import Path
sys.dont_write_bytecode = True
import stage_title_plan as p

def check(boot, eff):
    new_boot, new_eff, facts = p.transformed_copy(boot, eff)
    assert sum(a != b for a,b in zip(boot,new_boot)) == 14
    assert sum(a != b for a,b in zip(eff,new_eff)) == 1
    rejects = 0
    for name, off in [('boot',0), ('boot',p.VOICE_CALL-0x8000f800), ('eff',0), ('eff',p.HOLD)]:
        x,y = bytearray(boot),bytearray(eff)
        (x if name == 'boot' else y)[off] ^= 1
        try: p.plan(bytes(x),bytes(y))
        except ValueError: rejects += 1
        else: raise AssertionError('Altered input accepted')
    model_path = Path(__file__).resolve().parents[2]/'implementation/loader/mips_model.py'
    spec=importlib.util.spec_from_file_location('stage_model',model_path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    begin,end=0x80059268,0x80059300
    code=m.words(boot[begin-0x8000f800:end-0x8000f800],begin)
    for hold in (2,180):
        regs=list(range(32));regs[4]=0x80180000;regs[29]=0x801f0000;regs[31]=0x80000100
        vm=m.Machine(code,begin,regs)
        vm.put(regs[4]+25,0,1);vm.put(regs[4]+16,0x801c19e0)
        vm.put(0x801c19e0,hold,1)
        for _ in range(80):
            if vm.pc==regs[31]:break
            vm.step()
        else:raise AssertionError('Interpreter did not return')
        assert vm.r[2]==0x801c19e1 and vm.get(regs[4]+25,1)==hold-1
        assert all(vm.r[r]==regs[r] for r in (16,17,29,31))
        assert not vm.load_hazards
    return dict(facts, input_rejections=rejects, delay_model_cases=2,
                changed_boot_bytes=14,changed_job_bytes=1,
                candidate_boot_sha256=p.sha(new_boot),candidate_job_sha256=p.sha(new_eff))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('boot',type=Path);a.add_argument('map_eff',type=Path)
    v=a.parse_args();print(json.dumps(check(v.boot.read_bytes(),v.map_eff.read_bytes()),indent=2))
