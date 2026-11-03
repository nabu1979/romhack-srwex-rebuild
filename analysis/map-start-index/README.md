# EX MAP-start EFFECT index reuse — isolated ownership candidate

部品単位の調査・契約・試験記録。初期の「candidate／未組込み／未確認」は当時または単体出力の範囲を指す。現統合版の仕様・配布・受入は[研究索引](../../docs/RESEARCH_INDEX.md)を参照。

A **native MIPS candidate is implemented but not integrated** in this component
task. `native_cache.py` and `test_native.py` are the current candidate. `contract.py`
and `test_contract.py` retain the earlier isolated ownership model.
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
- The parent-approved native reservation is code8020E000..80210000,
  state8021E000..8021E100 and pairs8021E100..8021E118. Parent owns layout/build
  integration and the existing root-reset adapter.

## Independently verified native seams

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
model. Native allocation, original preimages and composed emitted instruction tests are
now checked locally as described below. Root-adapter and whole-build integration
remain parent-owned and are not claimed by this component alone.

```sh
python -B analysis/map-start-index/test_contract.py
```

Result:52 synthetic checks pass. This does not execute a game, CD DMA or emulator.

## Native candidate and bounded verification

`emit(base=8020E000, state=8021E000, pairs=8021E100)` returns code, entries and
exact original/new patch words. Code is2912B. State ACT+0, GEN+4, VALID+8,
DEPTH+12, fifteen prefix words+16..75 and original script-table pointer+80.
The root adapter **must clear ACT and VALID on every root reset**, preserving GEN;
there is no competing root-reset patch here. Only cold initialization resets GEN.
START increments GEN, refusing wrap; END clears ACT/VALID. Main VM table pointer
800105F8 must equal independently read800105FC. The native code does not invent
an unobserved current-root global: exact START observation, full bounded prefix,
matching table pointer and mandatory root-reset invalidation together scope reuse.

Only original synchronous header result0, file17/index189, exact format/shift,
original missing index pointer, staging address, EX directory BCD origin47:18:50
(LBA212750), file length and all six known index words may publish24B. Hits also
require exact issuing subcommand operands80010BDF/80010BEB/80010BF7 and the same
full prefix. Mode flags other than exact17 retain original behavior. Neither the
global index pointer nor payload/decoded bytes are replaced or retained. Original
branch and SLLV delay instruction are replayed on both header success and failure.

Potential saving per observed successful scope is **three2048B header reads
(6144B) and their three setup/seek/sync sequences**. The initial189 read and all
three effect payload reads/consumers remain original. This is not measured time
saved; an unobserved START or rejected ownership guard simply leaves original I/O.

`test_native.py` uses private SHA-authenticated EX BOOT continuations plus synthetic
metadata. Eighteen differential cases compare original lowRAM index consumption
with the owned highRAM index through actual sync/async payload-dispatch instructions,
covering indices179..181 at depths0,2,15. Other tests cover all incoming registers,
stack, load delays, original branch/delay semantics, missing/failed publication,
identity/prefix changes, generation wrap, end/root invalidation, unsupported modes
and nonmissing original pointers. The reused self-authored small MIPS model adds
SLLV for the original loader's delay instruction. No game/emulator/CD DMA runs.

```sh
python -B analysis/map-start-index/test_contract.py
python -B analysis/map-start-index/test_native.py
```

Parent integration must verify every patch preimage, add cold initialization,
compose the root invalidation stores with existing behavior, and independently
check all reservations. This component task changes no media or other subsystem.
