# EX MAP-start EFFECT index reuse — isolated ownership candidate

This is **not implemented native MIPS and is not integrated**. `contract.py` models
an optional adapter's ownership rules; `test_contract.py` tests synthetic inputs.
It does not load game assets, patch BOOT or build media. Existing EX prototype
and all SRW3 files remain unchanged.

## Scope and benefit

The SRW3 reference is
`analysis/ps1-ui/episode-title/index-cache-native/native_cache.py`.
This is an **EFFECT.BIN index** optimization, not music data caching. EX file ID17
has length3,008,393 and starts at LBA212750. Its first2,048 bytes match SRW3's
header exactly (SHA256 `f9760fd7f08570039812e0b5c528e98964f17148f14c7c0d62893f2f169dc879`).
Index pairs179–181 are identical. Only these24 immutable metadata bytes are
retained. Original effect payload reads and original lowRAM consumers remain.
Potential benefit is avoiding repeated header reads, **not eliminating the
three effect payload reads**; no measured timing claim is made.

The authenticated EX script starts at80010BCD. The three81/0D read commands
at80010BDE,80010BEA,80010BF6 request indices179,180,181; their paired consume
commands remain original. The proposed scope closes earlier than SRW3 at
80010C02, before81/1D/01, after those three read/consume pairs. Later EX scenario
branches differ, so SRW3's80010C77 scope-end must not be copied.

## Ownership contract

- Exact original BOOT authentication remains a native builder prerequisite.
- A START observation records the current root pointer, complete prefix and
  depth0..15, and increments a private generation. Generation wrap disables reuse.
- END and **every original root reset** invalidate the receipt. Prefix equality
  alone is not an epoch proof: an identical later root could otherwise reuse it.
- Publication requires successful original synchronous header-read completion:
  file17, index189, old index pointerFFFFFFFF, shift/format3, staging801C0000,
  same scope generation/context, exact file length/LBA, and exact expected pairs.
- A hit returns an owned index-array bias only for mode17/indices179..181 with
  an originalFFFFFFFF pointer. It never changes the global original pointer table.
- Any different ownership/file identity invalidates; unsupported requests retain
  their original pointer. No payload or decoder/GPU behavior is bypassed.
- The model's8021E100 is a synthetic reservation example, **not a parent-approved
  allocation**. A native component must receive explicit nonoverlapping storage.

## Native adaptation still required

Independently located EX seams:

| Role | Original EX address |
|---|---|
| Async index pointer load / original continuation | 800520A0 / 800520A8 |
| Sync index pointer load / original continuation | 800522E8 / 800522F0 |
| Header result branch / delay instruction | 80051C60 / 80051C64 |
| Header success / failure continuation | 80051C68 / 80051B38 |
| VM opcode load / increment / continuation | 80062E30 / 80062E34 / 80062E38 |
| Original189 load call | 8007ED54 → 8005228C |

The sync seam is inside the function already observed at8005228C for HP capture
invalidation. There is no patch-word collision, but that alone is insufficient:
entry observer must restore incoming SP/arguments/RA before the original prologue;
index adapter must preserve the already-created original frame and return through
its existing epilogue. File17 must not trigger that observer's file22 invalidation.
Header adapter must replay the original branch and delay instruction exactly,
including original failure. Both adapters need load-delay/register/stack tests.
VM fetch observer must preserve opcode and exactly one original increment.
The existing root-reset adapter must call index invalidation as well as its
current logic; no root-reset hook replacement or omission is authorized by this
model. Native code allocation, exact preimage verification and composed emitted
instruction tests remain outstanding. No native integration readiness is claimed.

```sh
python -B analysis/map-start-index/test_contract.py
```

Result:52 synthetic checks pass. This does not execute a game, CD DMA or emulator.
