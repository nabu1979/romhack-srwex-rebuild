"""EX GPU packet ownership: emitted MIPS test; real GPU calls are stubbed."""
from test_f_style import passive,finish
from test_native_display import fresh,start,run,STATE,bytesat
import native_display as n
for addr,val in [(0x8014b274,0x8019001c),(0x8014b278,0x80190a1c),(0x80122758,0),(0x80122754,0)]:
 c=fresh();c.put(addr,val);assert run(c,'prepare')==0
c=fresh(1,0);passive(c);old=bytesat(c,0x8014b274,8);start(c);assert run(c,'step')==0
assert (c.get(0x8014b274),c.get(0x8014b278))==n.GPU_PACKETS
finish(c,4);assert bytesat(c,0x8014b274,8)==old and c.sync_calls==2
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

# Both full native packet banks are borrowed and restored byte-for-byte.
c=fresh(1,0);passive(c)
patterns=[]
for j,base in enumerate(n.GPU_PACKETS):
 pattern=bytes((i*17+j*73)%256 for i in range(n.GPU_BYTES//2));patterns.append(pattern)
 for i,value in enumerate(pattern):c.put(base+i,value,1)
start(c);assert run(c,'step')==0
for base,backup,pattern in zip(n.GPU_PACKETS,n.GPU_BACKUP,patterns):
 assert bytesat(c,backup,len(pattern))==pattern
 for i in range(len(pattern)):c.put(base+i,0xA5,1)
 assert (base & 0xFFFFFF)+len(pattern)<=0x200000
finish(c,4)
for base,pattern in zip(n.GPU_PACKETS,patterns):assert bytesat(c,base,len(pattern))==pattern
assert c.sync_calls==2
# Initial GPU fence failure rejects before any packet lease mutation.
c=fresh(1,0);passive(c);start(c);before=[bytesat(c,p,n.GPU_BYTES//2)for p in n.GPU_PACKETS]
c.sync_result=0xffffffff;assert run(c,'step')==2
assert [bytesat(c,p,n.GPU_BYTES//2)for p in n.GPU_PACKETS]==before
print('PASS low-RAM DMA packet reachability, full-bank restore, prelease fence failure')

# Recheck the actual packet capacity after a blocking final fence.
c=fresh(1,0);passive(c);start(c);assert run(c,'step')==0
c.put(n.GPU_PACKETS[0],0xAABBCCDD)
c.sync_mutate=lambda cpu:cpu.put(0x8014b264,63,2) if cpu.sync_calls==2 else None
from test_native_display import clearq
clearq(c);c.put(STATE+n.SEEN,4);c.put(0x8014b464,1);assert run(c,'step')==0
for i in range(9):assert run(c,'step')==0
assert run(c,'step')==3 and c.get(n.GPU_PACKETS[0])==0xAABBCCDD
# A changed owner during the first fence is rejected before bytes are borrowed.
c=fresh(1,0);passive(c);start(c);before=bytesat(c,n.GPU_PACKETS[0],2560)
c.sync_mutate=lambda cpu:cpu.put(0x8014b264,63,2)
assert run(c,'step')==2 and bytesat(c,n.GPU_PACKETS[0],2560)==before
print('PASS post-fence packet ownership recheck at start and restoration')
