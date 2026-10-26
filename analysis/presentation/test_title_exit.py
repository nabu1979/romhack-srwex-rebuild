# SPDX-License-Identifier: MIT
"""EX exact exit deltas and native instruction model; not game/emulator proof."""
import importlib.util
import json
import struct
import sys
from collections import defaultdict
from pathlib import Path
import title_exit_plan as p


def test(boot,eff):
    nb,ne,report=p.transformed_copy(boot,eff)
    assert len(nb)==len(boot) and len(ne)==len(eff)
    for owner,original,target in [('boot',boot,nb),('eff',eff,ne)]:
        expected={off+i for name,off,_ in p.SITES if name==owner for i in range(3)}
        assert {i for i,(a,b) in enumerate(zip(original,target)) if a!=b}==expected
    # Original entry fade, title job graph/cleanup, exit return and all later
    # resource operations are byte-identical; composition checks v7 separately.
    assert nb[0x1493:0x1496]==boot[0x1493:0x1496]
    assert nb[0x14a8:]==boot[0x14a8:]
    assert ne[0x1840:0x184a]==eff[0x1840:0x184a]
    assert ne[0x184d:]==eff[0x184d:]
    for wrongb,wronge in [(boot[:-1],eff),(boot,eff[:-1]),(nb,eff),(boot,ne)]:
        try:p.plan(wrongb,wronge)
        except ValueError:pass
        else:raise AssertionError('Non-original input accepted')
    return report


def native_checks(b):
    root=Path(__file__).resolve().parents[1]
    spec=importlib.util.spec_from_file_location('ex_exit_model',root/'music-cache/mips_model.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    class CPU(m.Machine):
        def step(self):
            w=self.code[self.pc];fn=w&63
            if w>>26==0 and fn in (24,18):
                if fn==24:self.lo=m.signed(self.r[(w>>21)&31])*m.signed(self.r[(w>>16)&31])&0xffffffff
                else:self.r[(w>>11)&31]=self.lo
                self.pc,self.next_pc=self.next_pc,self.next_pc+4
                return
            super().step()
    code={}
    for lo,hi in [(0x80058cd8,0x80058f20),(0x800d3050,0x800d33fc),(0x80062e28,0x80062e98)]:
        code.update(m.words(b[lo-0x8000f800:hi-0x8000f800],lo))
    q=CPU(code,0,[0]*32);q.memory=defaultdict(int);end=0x8ffffff0
    def run(pc):
        q.pc=pc;q.next_pc=pc+4;q.pending_load=None;q.r[29]=0x801ff000;q.r[31]=end
        for _ in range(500000):
            if q.pc==end:break
            q.step()
        else:raise AssertionError('Native execution budget')
        assert not q.load_hazards and q.r[29]==0x801ff000
        return q.r[2]
    for pc in (0x801c184a,0x80010ca5):
        q.put(0x80133e88,pc+1);q.put(pc+1,2,2);start=len(q.writes)
        assert run(0x80062e60)==0xf000 and q.get(0x80133e88)==pc+3
        assert all(a==0x80133e88 for a,_,_ in q.writes[start:])
        # Actual F000 dispatch entry clears phase and fetches new opcode.
        q.put(pc+3,8,1);q.put(0x80133eb0,99);q.r[28]=0x80133c00
        q.pc=0x80062e28;q.next_pc=q.pc+4;q.pending_load=None
        for _ in range(20):
            if q.pc==0x80062bd4:break
            q.step()
        else:raise AssertionError('F000 fetch boundary')
        assert q.get(0x80133eb0)==0 and q.get(0x80133e88)==pc+4 and q.get(0x80133e8c)==8
    for colour in (0,1,31,992,31744,32767):
        for amount in (0,256):
            q.r[4]=colour;q.r[5]=amount
            assert run(0x80058e30)==(colour if amount==0 else 0)
    for i in range(4096):q.put(0x8019c000+2*i,0xffff,2)
    def fade(kind,step):
        q.put(0x80133eb0,0);q.put(0x80133e88,0x801df000)
        q.put(0x801df000,kind,1);q.put(0x801df001,step,1)
        for n in range(100):
            v=run(0x800d3050 if kind==0x46 else 0x800d3244)
            if v==0x6002:return n+1
            assert v==0
        raise AssertionError('Fade completion')
    rows=[]
    for step in (16,64):
        q.put(0x8014d710,1);q.put(0x8014d712,0,2)
        down=fade(0x47,step)
        assert q.get(0x8014d710)&1==0 and q.get(0x8014d712,2)==256
        up=fade(0x46,step)
        assert q.get(0x8014d710)&1 and q.get(0x8014d712,2)==0
        first=len(q.writes);later=fade(0x46,step)
        assert later==1 and not any(0x8019e000<=a<0x801a0000 for a,_,_ in q.writes[first:])
        assert q.get(0x8014d710)&1 and q.get(0x8014d712,2)==0
        rows.append({'step':step,'darken_calls':down,'brighten_calls':up,'already_bright_calls':later})
    return {'native_branch_and_phase_cases':2,'native_color_cases':12,'native_fades':rows,'palette_render_not_emulated':True}

if __name__=='__main__':
    b=Path(sys.argv[1]).read_bytes();e=Path(sys.argv[2]).read_bytes()
    print(json.dumps({'exact_delta_and_preservation':test(b,e),'native':native_checks(b),'runtime_verified':False},indent=2))
