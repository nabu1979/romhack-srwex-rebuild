from dataclasses import replace
from capture_contract import *
r = Receipt(1, NATURAL_OPERANDS[0], True, 0, RECT, DEST, True)
layout = {16:0x8018661C, 2:64, 28:0x8018E41C, 32:0x8018D41C,
          90:0,154:198,56:198,6:512,224:96,288:272,58:368,8:2048}
args = dict(epoch=1,map_authenticated=True,glyph_roots_authenticated=True,
            renderer=layout,task_pool_idle=True,queues_idle=True,owner_idle=True)
count = {'original':0,'sync':0,'read':0}
def original(): count['original']+=1; return 0xD002
def sync(): count['sync']+=1; return 0
def read(a,n): count['read']+=1; assert DEST <= a < DEST+BYTES; return bytes([n%251])*n
c=Capture()
assert c.observe(r,original,sync,read,lambda:r,lambda:(1,RECT,DEST,1,0))==0xD002
assert count=={'original':1,'sync':1,'read':2} and c.ready(**args)
assert not c.ready(**(args|{'epoch':2}))
for key,value in [(16,0),(2,63),(28,0),(32,0),(90,1),(154,197),(224,97),(288,271),(58,367)]:
 assert not c.ready(**(args|{'renderer':layout|{key:value}}))
for field,value in [('operand',0x801C0010),('direction',1),('authenticated_map',False),('epoch',0),('task_context',False),('destination',DEST+4),('rect',(832,0,85,256))]:
 before=count.copy();assert c.observe(replace(r,**{field:value}),original,sync,read,lambda:r,lambda:(1,RECT,DEST,1,0))==0xD002
 assert not c.captured and count['original']==before['original']+1 and count['sync']==before['sync']
assert c.observe(r,original,lambda:-1,read,lambda:r,lambda:(1,RECT,DEST,1,0))==0xD002 and not c.captured
assert c.observe(r,original,sync,read,lambda:replace(r,epoch=2),lambda:(1,RECT,DEST,1,0))==0xD002 and not c.captured
assert c.observe(r,original,sync,lambda a,n:b'',lambda:r,lambda:(1,RECT,DEST,1,0))==0xD002 and not c.captured
assert c.observe(r,lambda:0x6001,sync,read,lambda:r,lambda:(1,RECT,DEST,1,0))==0x6001 and not c.captured
print('PASS: original-once/return, fence timeout, receipt epoch/position/context, exact ranges, layout gates; synthetic contract only')
