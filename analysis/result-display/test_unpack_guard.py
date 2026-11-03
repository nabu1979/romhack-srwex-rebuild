"""EX native unpack flag may only repeat an already-set same-ID bit."""
from test_native_display import fresh,run,start,RECEIPT,STATE
changes=[(0x80133c3c,0x8019a06c,4),(0x8011a918,0x200,2),(0x8014e30f,0,1)]
for addr,value,width in changes:
 c=fresh();c.put(addr,value,width);before=dict(c.memory);assert run(c,'prepare')==0
 assert all(c.memory[k]==v for k,v in before.items() if 0x80000000<=k<0x801fef00)
# Identifier drift must reject even when new identifier's flag is also set.
for active in (False,True):
 for addr,value,width in changes+[(0x8019a068,1,2)]:
  c=fresh();start(c)
  if active:assert run(c,'step')==0
  c.put(addr,value,width);c.put(0x8014e310,1,1)
  before=dict(c.memory);result=run(c,'step');assert result == (3 if active else 2),result
  # No gameplay-byte rollback/write to conceal the changed owner.
  assert c.get(addr,width)==value
  assert c.get(0x8014e310,1)==1
print('PASS 3 prepare rejection + 8 prelease/active owner, ID, table, flag drift cases; no gameplay flag writes')
for ident in (1,7,8,255,0x7fff,0xffff):
 c=fresh();c.put(0x8019a068,ident,2)
 idx=(ident+0x1ff)&0xffff;addr=0x8014e2d0+(idx>>3);mask=1<<(idx&7)
 c.put(addr,mask,1);start(c);assert run(c,'step')==0
 assert c.get(addr,1)==mask
print('PASS 6 variable-ID bit addressing cases including 16-bit wrap; native writes remain pre-set')

