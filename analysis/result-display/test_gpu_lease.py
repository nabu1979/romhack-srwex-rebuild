"""EX GPU packet ownership: emitted MIPS test; real GPU calls are stubbed."""
from test_f_style import passive,finish
from test_native_display import fresh,start,run,STATE,bytesat
import native_display as n
for addr,val in [(0x8014b274,0x8019001c),(0x8014b278,0x80190a1c),(0x80122758,0),(0x80122754,0)]:
 c=fresh();c.put(addr,val);assert run(c,'prepare')==0
c=fresh(1,0);passive(c);old=bytesat(c,0x8014b274,8);start(c);assert run(c,'step')==0
assert (c.get(0x8014b274),c.get(0x8014b278))==n.GPU_PACKETS
finish(c,4);assert bytesat(c,0x8014b274,8)==old and c.sync_calls==1
for target in ('timeout','table','pointer'):
 c=fresh(1,0);passive(c);start(c);assert run(c,'step')==0
 if target=='timeout':c.sync_result=0xffffffff
 if target=='table':c.put(0x80122754,0)
 if target=='pointer':c.put(0x8014b274,0)
 # Fault quarantines rather than restoring in-flight or unowned resources.
 if target=='pointer':assert run(c,'step')==3
 else:
  from test_native_display import clearq
  clearq(c);c.put(STATE+n.SEEN,4);c.put(0x8014b464,1);assert run(c,'step')==0
  for i in range(9):assert run(c,'step')==0
  assert run(c,'step')==3
  assert (c.get(0x8014b274),c.get(0x8014b278))==n.GPU_PACKETS
print('PASS EX packet lease, DrawSync fence, timeout/table/pointer quarantine; no GPU execution')
