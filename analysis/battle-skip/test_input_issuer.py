# SPDX-License-Identifier: MIT
"""Synthetic original-prompt input lifecycle; no game execution/media."""
import json,hashlib
import input_issuer as q
from control_component import GENERATION,ADMISSION,STATE_BYTES,MAX_DEPTH
from mips_model import Machine,words
BASE=0x80200800;STATE=0x80216000;RECEIPT=0x80216100
blob,rows,labels=q.emit(BASE,STATE,receipt=RECEIPT)
count=0

def step(memory=None,role='player',depth=1,moved=False,buttons=0,phase=None,foreign=False,mutate=None):
 global count
 r=[0xA000+i for i in range(32)];r[29]=0x801F0000;r[31]=0x80000080;r[4]=buttons;r[5]=0;r[19]=buttons;r[2]=0
 m=Machine(words(blob,BASE),labels[role],r)
 if memory is not None:m.memory=dict(memory)
 else:
  for i in range(0,STATE_BYTES,4):m.put(STATE+i,0)
  m.put(RECEIPT,0)
 m.put(q.OPERAND,q.PLAYER_OPERAND if role=='player'else q.ENEMY_OPERAND);m.put(q.DEPTH,depth)
 for i in range(16):m.put(q.PREFIX+4*i,0x80010004+i*8)
 if depth>0 and depth<=16:m.put(q.PREFIX+(depth-1)*4,q.ENEMY_RETURN if role=='enemy'else q.PLAYER_RETURNS[int(moved)])
 if foreign and depth>0:m.put(q.PREFIX+(depth-1)*4,0x80012000)
 m.put(q.CURRENT,buttons,2);m.put(q.REPEAT,buttons,2)
 m.put(q.MENU,10 if role=='player'else 11,1)
 m.put(q.SELECTION+10,0,1);m.put(q.SELECTION+11,0,1);m.put(q.REMAP,0,1)
 m.put(q.COMMAND_PRIMARY,2,1);m.put(q.COMMAND_COUNTER,3,1)
 if phase is not None:m.put(STATE,phase)
 if mutate:mutate(m)
 before=dict(m.memory)
 stop=0x800647BC if role=='player'else 0x800638B0
 for _ in range(3000):
  if m.pc==stop:break
  m.step()
 else:raise AssertionError('nontermination')
 assert not m.load_hazards
 accepted=m.get(STATE)==3
 want=[0]+r[1:]
 if role=='player':want[2]=m.get(q.OPERAND);want[4]=buttons|(0x20 if accepted else 0)
 else:
  want[19]=buttons|(0x20 if accepted else 0);want[16]=want[19]|r[2];want[2]=want[16]&0x20
 # synthetic negative changes to v0/a0/a1/s3 are checked separately below
 if not mutate:assert m.r==want,(role,accepted,m.r,want)
 assert m.get(STATE+ADMISSION)==0,'input must NEVER establish gameplay admission'
 assert all(STATE<=p<STATE+STATE_BYTES or RECEIPT<=p<RECEIPT+256 or r[29]-48<=p<r[29] for p,_,_ in m.writes)
 for p,v in before.items():
  if not(STATE<=p<STATE+STATE_BYTES or RECEIPT<=p<RECEIPT+256 or r[29]-48<=p<r[29]):assert m.memory[p]==v
 count+=1
 return m

for role,moved,depth in [('player',False,1),('player',True,1),('player',True,15),('enemy',False,2),('enemy',False,6),('enemy',False,15)]:
 m=step(role=role,moved=moved,depth=depth);assert m.get(STATE)==7
 token=m.get(STATE+GENERATION);assert token>0
 m=step(m.memory,role=role,moved=moved,depth=depth,buttons=0x80);assert m.get(STATE)==3 and m.get(STATE+GENERATION)==token
 # A pending request dies at next sample. Holding Square cannot reissue it.
 m=step(m.memory,role=role,moved=moved,depth=depth,buttons=0x80);assert m.get(STATE)==0
 # Ordinary Circle following cancellation never inherits Square.
 m=step(m.memory,role=role,moved=moved,depth=depth,buttons=0x20);assert m.get(STATE)==0
 m=step(m.memory,role=role,moved=moved,depth=depth);assert m.get(STATE)==7
for kwargs in [dict(buttons=0x80),dict(depth=0),dict(depth=16),dict(foreign=True),dict(role='enemy',foreign=True)]:
 assert step(**kwargs).get(STATE)==0
for mutate in [lambda m:m.put(q.MENU,9,1),lambda m:m.put(q.SELECTION+10,1,1),lambda m:m.put(q.REMAP,1,1),lambda m:m.put(q.OPERAND,4),lambda m:m.r.__setitem__(5,1),lambda m:m.r.__setitem__(4,0x80),lambda m:m.put(STATE+GENERATION,0xFFFFFFFF)]:
 assert step(mutate=mutate).get(STATE)==0
for mutate in [lambda m:m.r.__setitem__(2,0x20),lambda m:m.r.__setitem__(19,0x20)]:
 assert step(role='enemy',mutate=mutate).get(STATE)==0
m=step(depth=15);assert m.get(STATE)==7
assert step(m.memory,depth=15,buttons=0x80,mutate=lambda m:m.put(q.PREFIX,0x80012222)).get(STATE)==0
assert step(m.memory,depth=14,buttons=0x80).get(STATE)==0
assert step(m.memory,depth=15,buttons=0xC0).get(STATE)==0
assert step(m.memory,depth=15,buttons=0x80,mutate=lambda m:m.put(q.REPEAT,0,2)).get(STATE)==0
for ph in [1,5]:
 m=step(mutate=lambda m,ph=ph:m.put(RECEIPT,ph));assert m.get(RECEIPT)==0 and m.get(STATE)==7
for ph in [2,3,4,6]:
 m=step(mutate=lambda m,ph=ph:m.put(RECEIPT,ph));assert m.get(RECEIPT)==ph and m.get(STATE)==0
# Enemy logical remap captures original confirmed command semantics.
for selection,remap,expected in [(0,0,3),(1,2,0xFD),(2,3,0xFC),(3,0,3)]:
 def choice(m,selection=selection,remap=remap):
  m.put(q.SELECTION+11,selection,1);m.put(q.REMAP+selection,remap,1)
 m=step(role='enemy',mutate=choice);assert m.get(STATE)==7
 assert [m.get(STATE+x) for x in (q.CHOICE,q.EXPECTED_COUNTER,q.ROLE,q.PRIMARY)]==[remap,expected,1,2]
 n=step(m.memory,role='enemy',buttons=0x80,mutate=choice);assert n.get(STATE)==3
 for field in [q.CHOICE,q.EXPECTED_COUNTER,q.ROLE,q.PRIMARY]:
  def changed(z,field=field):
   choice(z);z.put(STATE+field,z.get(STATE+field)^1)
  assert step(m.memory,role='enemy',buttons=0x80,mutate=changed).get(STATE)==0
for remap in [1,4,255]:
 assert step(role='enemy',mutate=lambda m,remap=remap:m.put(q.REMAP,remap,1)).get(STATE)==0
assert step(role='enemy',mutate=lambda m:m.put(q.SELECTION+11,4,1)).get(STATE)==0
# Changing selected logical choice without release rejects the old receipt.
m=step(role='enemy')
assert step(m.memory,role='enemy',buttons=0x80,mutate=lambda m:m.put(q.REMAP,2,1)).get(STATE)==0
assert step(m.memory,role='enemy',buttons=0x80,mutate=lambda m:m.put(q.COMMAND_COUNTER,4,1)).get(STATE)==0
assert step(m.memory,role='enemy',buttons=0x80,mutate=lambda m:m.put(q.COMMAND_PRIMARY,4,1)).get(STATE)==0
# Root initializer ABI; phase/admission/depth cleared, generation retained.
r=[i for i in range(32)];r[29]=0x801F0000;r[31]=0x80000080
z=Machine(words(blob,BASE),labels['root_reset'],r);z.put(STATE,3);z.put(STATE+4,15);z.put(STATE+ADMISSION,1);z.put(STATE+GENERATION,77)
for _ in range(100):
 if z.pc==r[31]:break
 z.step()
assert z.r==r and not z.load_hazards and z.get(STATE)==z.get(STATE+4)==z.get(STATE+ADMISSION)==0 and z.get(STATE+GENERATION)==77
count+=1
print(json.dumps({'schema':'ex-input-issuer-synthetic-v1','cases':count,'passed':True,'bytes':len(blob),'sha256':hashlib.sha256(blob).hexdigest(),'media_changed':False,'runtime_verified':False,'gameplay_admission_implemented':False,'display_implemented':False},indent=2))
