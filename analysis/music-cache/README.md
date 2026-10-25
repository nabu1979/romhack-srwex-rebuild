# EX music raw-chunk component

Locally built, **not integrated into media or runtime verified**. Requires pinned
SLPS_025.29 BOOT SHA256
`9cdc5cd2a63540d62a8f9c2edaa837eea6e06fb30580777a989f393f1e106f7b`.

This reuses self-authored SRW3 source from completed reference
`10b3cf948b99e16ca9bc5906ca429b4b3ecfc79a`: the Assembler class from
`episode-title/index-cache-native/native_cache.py`, shared allocator from
`expanded-ram-cache/music-resident-native/shared_pool/shared_pool.py`, bridge and
synthetic test pattern from `expanded-ram-cache/music-chunk-cache-native/`, and
small MIPS model from `opening-telop/native-fastforward-review/mips_model.py`.
Original MIT attribution is retained where provided. EX bindings were decoded
independently from its private original BOOT, not inferred from a global delta.

## Boundaries

- Only the mode6006 music reads at 800505B0 and 8004ECA8 are adapted. The similar
  mode6007 call at 80050730 is deliberately not included.
- Same lowRAM destination, stack arguments, delay slot, sound state, sequence
  opening/closing and original SDK/SPU copy remain. No highRAM pointer reaches SDK.
- Eligibility: backend1, decode-1, sector-aligned offset, nonzero logical length
  at most30000h, equal aligned raw/decode destination, rounded span entirely
  inside801C0000..801F0000. Copy includes sector padding, not just logical bytes.
- Hit only when original CD queue and SDK remaining count are zero. The published
  chunk is pinned only during synchronous CPU copying back to original lowRAM.
- On miss, original read is used. Only successful no-decode completion at
  80053B9C/A0 captures bytes. Job ID/generation, mode/backend/offset/length and
  destinations must still match. Original status and queue decrement occur once.
- Five direct allocator calls in this exact BOOT are observed to distinguish slot
  reuse. 32-bit generation overflow disables cache until cold init rather than
  allowing an ABA match. No image adapter or normalized-image retention exists.
- Fixed-media namespace4/format1; media swap and old save-state resume unsupported.

## Proposed integration allocation

Code is within80200000..80210000: allocator80208000, bridge8020C000,
observer8020D000, init8020D100. Metadata80210000..80210C20;
state80214000..80214050; generations80214100..80214120;
payload80300000..80800000 (5MiB). This is an isolated component proposal;
parent integration must independently reserve these regions, check conflicts,
probe independent8MiB banks, and load/init before publishing hooks. Original
lowRAM heap is not reduced. Other components must not reuse these ranges.

## Evidence

`test_component.py` executes emitted bridge/allocator/observer and private
original EX caller/allocation/completion instructions with synthetic payloads.
It checks A-B-A with2 reads; padded byte equality; original sound-state
comparison; saved registers/stack; stale or incomplete job rejection;
unaligned/wrapped/out-of-range fallback; queue/SDK-busy ordering; generation
wrap disabling. It does not execute actual CD DMA, SPU, game assets or a game.

```sh
python analysis/music-cache/test_component.py
python analysis/music-cache/build_component.py \
 --boot private/original-identity/BOOT.bin --out private/music-component-v1
```

Builder rejects wrong BOOT, unrecognized direct allocation callers, mismatching
call/status preimages and local code overlaps. It emits only authored code into
private files plus a component manifest. It does not patch BOOT or create media.
