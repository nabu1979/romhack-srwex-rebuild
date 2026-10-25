# SPDX-License-Identifier: MIT
"""Synthetic ownership and noninterference checks; no original assets loaded."""
from dataclasses import replace
import json
from contract import *

ctx = Context(0x80010B00, 2, (0x80011000, 0x80012000))
identity = FileIdentity()
count = 0

def ready():
    global count
    s = IndexScope(0x8021E100)
    s.fetch(START, ctx)
    assert s.fill(FillReceipt(ctx, identity, s.generation))
    count += 1
    return s

for index, pair in zip(PAIR_INDICES, PAIRS):
    s = ready()
    base = s.lookup(ctx, identity, FILE_ID, index, 0xFFFFFFFF)
    assert base + 8 * index == s.pair_address + 8 * (index - 179)
    assert s.pairs[index - 179] == pair
    for mode, other, ptr in [(6,index,0xFFFFFFFF),(17,178,0xFFFFFFFF),
                             (17,182,0xFFFFFFFF),(17,index,0x80180000)]:
        assert s.lookup(ctx,identity,mode,other,ptr) == ptr
        assert s.pairs == PAIRS
        count += 1

for field, value in [('result',-1),('result',1),('index',188),('shift',2),
                     ('format',2),('destination',STAGING+4),('old_pointer',0),
                     ('generation',0),('pairs',((1,2),)*3)]:
    s = IndexScope(0x8021E100);s.fetch(START,ctx)
    receipt = FillReceipt(ctx,identity,s.generation)
    assert not s.fill(replace(receipt, **{field:value}))
    assert s.context is None and s.pairs is None
    count += 1

for field, value in [('file_id',6),('length',FILE_LENGTH+1),('lba',LBA+1),
                     ('original_index_pointer',0x80180000)]:
    s=ready();other=replace(identity, **{field:value})
    assert s.lookup(ctx,other,17,179,0xFFFFFFFF)==0xFFFFFFFF
    assert s.context is None
    count += 1

for other in [replace(ctx,root=0x80010B04),Context(ctx.root,1,ctx.prefix[:1]),
              Context(ctx.root,2,(ctx.prefix[0],0x80012004))]:
    s=ready();assert s.lookup(other,identity,17,179,0xFFFFFFFF)==0xFFFFFFFF
    assert s.context is None
    count += 1

for boundary in ['end','reset','restart']:
    s=ready();old=s.generation
    if boundary=='end':s.fetch(END,ctx)
    elif boundary=='reset':s.root_reset()
    else:s.fetch(START,ctx)
    assert s.lookup(ctx,identity,17,179,0xFFFFFFFF)==0xFFFFFFFF
    if boundary=='restart':assert s.generation==old+1
    count+=1

# A new identical root cannot inherit old metadata after explicit root invalidation.
s=ready();s.root_reset();s.fetch(START,ctx)
assert not s.fill(FillReceipt(ctx,identity,s.generation-1));count+=1
s=ready();s.generation=0xFFFFFFFF;s.fetch(START,ctx)
assert s.disabled and s.context is None;count+=1
for bad in [Context(ctx.root,16,tuple([ctx.root]*16)),Context(ctx.root,1,()),
            Context(0,0,()),Context(ctx.root,1,(0x80200000,))]:
    s=IndexScope(0x8021E100);s.fetch(START,bad);assert s.context is None;count+=1
print(json.dumps({'schema':'ex-map-start-index-contract-v1','checks':count,
                  'passed':True,'native_adapter_implemented':False,
                  'media_modified':False,'runtime_verified':False},indent=2))
