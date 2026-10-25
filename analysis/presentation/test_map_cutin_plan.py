# SPDX-License-Identifier: MIT
"""Read original inputs; transformed bytes remain in memory only."""
import argparse
from pathlib import Path
import struct
import map_cutin_plan as m

def walk_cleanup(data, start, stack):
    pc, trace = start, []
    for _ in range(24):
        op = data[pc]
        if op == 3:
            pc += 1 + struct.unpack_from('<h',data,pc+1)[0]
            continue
        trace.append((op, data[pc+1] if op != 8 else None))
        if op == 8:
            return stack.pop(), trace
        if op == 0x7b: n=2
        elif op == 0x0a: n=3
        elif op == 0x7c: n=8
        elif op == 0x81 and data[pc+1] == 0x1c: n=2
        elif op == 0x61 and data[pc+1] == 3: n=2
        elif op == 0x61 and data[pc+1] == 4: n=3
        else: raise AssertionError('Unexpected presentation opcode '+hex(pc))
        pc += n
    raise AssertionError('Unbounded flow')

def run(boot, original):
    cases=0
    for title in (False, True):
        eff=bytearray(original)
        if title: eff[0x19e0]=180
        eff=bytes(eff);out,report=m.transformed_copy(boot,eff)
        assert len(out)==53826 and out[0x19e0]==eff[0x19e0]
        assert out[0xcb0a:0xcb17]==eff[0xcb0a:0xcb17]
        assert out[0xcb3c:0xcb50]==eff[0xcb3c:0xcb50]
        assert out[0xcdf4:0xcdf7]==eff[0xcdf4:0xcdf7]
        assert out[0xce44:0xce47]==eff[0xce44:0xce47]
        assert out[53826:]==b''
        for effect,main,ret in ((0x4d,0x46b5,0x46c0),(0x4e,0x4a85,0x4a90)):
            assert all(m.effect_route(out,effect,r)==main for r in (False,True))
            stack=[123,ret];pc,trace=walk_cleanup(out,0xcb17,stack)
            assert pc==ret and stack==[123]
            assert trace==[(0x61,3),(0x61,4),(0x81,0x1c),(0x7b,1),(0x7c,0),(0x7b,0),(8,None)]
            assert not any(op in (0x76,0x70,0x69) for op,_ in trace)
        assert m.effect_route(out,0x4f)==m.effect_route(eff,0x4f)==0x4be8
        cases+=2
        print(('title+' if title else '')+'cutin SHA256 '+report['output_sha256'])
    for off in (0,0x19e0,0xcb0a,0xcb17,0xcb3c,0xcdf4,0xce44,len(original)-1):
        bad=bytearray(original);bad[off]^=1
        try:m.transformed_copy(boot,bytes(bad))
        except ValueError:cases+=1
        else:raise AssertionError('Mutation accepted')
    for bad in (original[:-1],original+b'\0'):
        try:m.transformed_copy(boot,bad)
        except ValueError:cases+=1
        else:raise AssertionError('Length accepted')
    bad=bytearray(boot);bad[2048]^=1
    try:m.transformed_copy(bytes(bad),original)
    except ValueError:cases+=1
    else:raise AssertionError('Wrong executable accepted')
    assert m.relative_branch(0xcb17,0xcb3c)==bytes((3,0x24,0))
    print(str(cases)+' bounded flow/rejection checks passed; no runtime/media verification')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--boot',type=Path,required=True);p.add_argument('--map-eff',type=Path,required=True);a=p.parse_args();run(a.boot.read_bytes(),a.map_eff.read_bytes())
