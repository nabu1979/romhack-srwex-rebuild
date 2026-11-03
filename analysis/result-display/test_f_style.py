"""F-style outcomes with EX receipt/lease invariants; native renderer is stubbed."""
import struct
import native_display as n
from test_native_display import *
def passive(c):c.put(0x80133fbd,251,1);c.put(CONTROL+84,251)
def queued(c):return [c.get(0x8014b468+i*16+4)for i in range(32)if c.get(0x8014b468+i*16+1,1)!=255]
def finish(c,bit):
 clearq(c);c.put(STATE+n.SEEN,bit);c.put(0x8014b464,1)
 assert run(c,'step')==0 and c.get(STATE)==4
 for i in range(10):assert run(c,'step')==0
# MISS is a real owned display, not immediate receipt completion.
for flag in (0,1):
 c=fresh(flag,0);passive(c)
 for i in range(n.DESC_BYTES):c.put(0x8018ee02+i,(i*13+7)&255,1)
 spans=[(0x8018ee02,n.DESC_BYTES),(0x8018d4dc,544),(0x8019e000,544),(0x8014b468,512),(0x8018661c,2560)]
 before=[bytesat(c,a,z)for a,z in spans];game=bytesat(c,0x80134018,16)
 start(c);assert c.get(STATE+n.REQUEST+6,2)==1 and c.get(STATE+n.REQUEST+24)==1
 assert run(c,'step')==0 and c.get(STATE)==5
 assert queued(c)==[x['entries']['miss_script']]
 assert bytesat(c,0x8018ee02,n.DESC_BYTES)==n.miss_descriptors()
 finish(c,4);assert c.get(STATE)==7
 assert [bytesat(c,a,z)for a,z in spans]==before and bytesat(c,0x80134018,16)==game
 assert run(c,'step')==1
# Hit zero uses the numeric root, not MISS or the old zero root.
c=fresh(3,0);passive(c);start(c);assert run(c,'step')==0
assert c.get(STATE)==3 and queued(c)==[n.RENDER_BASE+0x133a]
assert c.get(STATE+n.REQUEST+6,2)==0
finish(c,1);assert c.get(STATE)==7
# Both misses are two ordered result displays, while a dead target never counters.
c=fresh(1,0);start(c);assert c.get(STATE+n.REQUEST+24)==3
assert run(c,'step')==0;finish(c,4);assert c.get(STATE)==5 and c.get(STATE+n.SIDE)==1
finish(c,4);assert c.get(STATE)==7
c=fresh(11,100);start(c);assert c.get(STATE+n.REQUEST+24)==1
# New root accepted only in our code range; foreign pointers quarantine.
for ptr,expected in [(x['entries']['miss_script'],0),(x['entries']['miss_script_end'],3),(n.RENDER_BASE+0x16bf,3)]:
 c=fresh(1,0);passive(c);start(c);assert run(c,'step')==0;clearq(c)
 c.put(0x8018661c,1);c.put(0x8018661c+16,ptr);assert run(c,'step')==expected
# The extended backup is disjoint from legacy saved receipt/raw/queue data.
assert n.EXTRA_DESC>=4874 and n.EXTRA_DESC+n.DESC_BYTES-238<=n.STATE_BYTES
assert n.MISS_SCRIPT==bytes.fromhex('fb0001bf03c0b5c32df580ff')
d=n.miss_descriptors();canvas={}
for off in range(0,len(d),14):
 page,pal,u,v,w,h,ax,ay,link=struct.unpack_from('<HH4BhhH',d,off)
 assert (page,pal,u,h)==(5,13,99,1) and v in (230,231)
 assert link==int(off+14<len(d))
 for dx in range(w):canvas[7-ax+dx,10-ay]=2 if v==230 else 1
for y,row in enumerate(('101011101110111','111001001000100','111001001110111','101001000010001','101011101110111')):
 for xx,value in enumerate(row):
  if value=='1':assert canvas.get((xx,y))==2
print({'f_style_outcomes':'PASS','full_644_descriptor_restore':True,'native_renderer':'stubbed','game_execution':False})
# Unexpected atlas fields must fail before any original-state mutation.
for off,value in [(2,99),(156,99),(658,0),(690,0),(722,0)]:
 c=fresh();c.put(PAYLOAD+off,value,2);before={k:v for k,v in c.memory.items()if k<0x801fef00}
 assert run(c,'prepare')==0
 assert all(c.memory[k]==v for k,v in before.items())
print('PASS unexpected captured F-normalization fields fail closed')

for capacity in (0,1,45,46,63,65):
 c=fresh();c.put(0x8014b264,capacity,2);assert run(c,'prepare')==0
for capacity in (64,):
 c=fresh();c.put(0x8014b264,capacity,2);start(c)
print('PASS authenticated native packet capacity 64 covers 46 MISS rows')
# Mixed two-sided displays retain ordering and re-install numeric metadata after MISS.
for first_miss,second_miss in [(True,False),(False,True),(False,False)]:
 c=fresh(1 if first_miss else 3,0);c.put(0x80134018,1 if second_miss else 3,2)
 start(c);assert c.get(STATE+n.REQUEST+24)==3
 assert run(c,'step')==0
 assert c.get(STATE)==(5 if first_miss else 3)
 finish(c,4 if first_miss else 1);assert c.get(STATE+n.SIDE)==1
 assert c.get(STATE)==(5 if second_miss else 3)
 if not second_miss:
  assert all(c.get(0x8018ee02+off,2)==13 for off in range(2,157,14))
 finish(c,4 if second_miss else 1);assert c.get(STATE)==7
# Both idle/passive actions are not a second attack and never acquire MISS.
for command,flags in [(251,1),(252,0x21),(253,0x31)]:
 c=fresh(flags,0);c.put(0x80133fbd,command,1);c.put(CONTROL+84,command)
 if command!=251:c.put(CONTROL+88,1);c.put(CONTROL+80,3 if command==252 else 2)
 start(c);assert c.get(STATE+n.REQUEST+24)==1 and c.get(STATE+n.REQUEST+18,2)==0
print('PASS mixed MISS/zero order and passive counter exclusion')
