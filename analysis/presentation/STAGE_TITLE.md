# EX stage-title presentation: independent static candidate

部品単位の調査・契約・試験記録。初期の「candidate／未組込み／未確認」は当時または単体出力の範囲を指す。現統合版の仕様・配布・受入は[研究索引](../../docs/RESEARCH_INDEX.md)を参照。

## Intended visible difference

During each stage introduction, retain the map rather than replacing it with a
route-specific title backdrop. Keep the original EX title graphics/animation,
stop only the dedicated spoken stage-title command, and add a longer final
reading hold. This is **not** a new stage-title feature (EX already has one), and
not the transplantation of SRW3 graphics or timing offsets.

This candidate is source/preimage preparation only. No modified media was
written by this analysis; actual route visibility, map palette/overlay state,
readability and continuation require emulator/user confirmation.

## Independently identified EX control flow

Pinned original `SLPS_025.29` and raw `MAP_EFF.BIN` identities are in
`stage_title_plan.py`. No original game bytes/assets are included in these files.

- Three BOOT title-background commands at `80010C6B`, `80010C7C`, `80010C8D`
  select `96`, `97`, `98`; each path converges at `80010C90`.
- The EX `81/12` handler is `8009ED50`. It loads selector+2 through `800700CC`
  and changes overlay state. Candidate skips these three specific invocations,
  not the shared loader or any other background operation.
- The common `80/0A` map flag operand is `80010C92`. Handler `80080D08` clears
  bit0 for operand0 and sets it for1. Candidate keeps that bit set during title.
- Main branch opcode03 handler `80062E60` adds a signed16 offset to the operand
  pointer. Replacing each three-byte background command with a +2 branch lands
  on the following original instruction; all other route commands stay intact.
- Main `81/1F` titlevoice handler `8009F1A0` selects an ID using game state+18
  and table`8011A780`, builds command `0D017Bxx`, and calls `8004E6B4` at
  `8009F1CC`. Only that JAL is disabled. The OR in its delay slot, return6001,
  root audio-idle wait and following signals remain original. This changes
  every caller of that titlevoice handler; listening/all-stage coverage absent.
- MAP_EFF root`1834` uses main76/00. Handler`800D6910` computes child pointer
  from operand`183D` +17 = `184E`. The root waits signal14, invokes titlevoice,
  waits audio idle, sets signal15, waits cleanup0, then continues.
- Child`184E..19EA` has90 decoded instructions. All14 conditional/unconditional
  branch targets are aligned, forward, within this child, and before its final
  hold. Native child sprite creation uses EX paths; all are retained.
- At`19E0` original small opcode2 is followed by signal14, wait15, cleanup3,
  cleanup0, termination. Candidate changes only this opcode to180. The EX job
  interpreter`80059268` treats opcodes<191 as waits, initializes counter to
  operand−1 and advances one byte. The corresponding original delay code,
  not an SRW3 address, was exercised in the small MIPS model.

## Comparison to SRW3

Reference: completed SRW3 commit `10b3cf948b99e16ca9bc5906ca429b4b3ecfc79a`,
`analysis/ps1-ui/episode-title/native-map-overlay/{build_native.py,REPORT_ja.md}`.
SRW3 changed one background path and a final delay102→180. EX has three
background paths, a different child animation and final delay2→180. The desired
180 is a selected update count, **not** equal measured wall time or proven
identical visible duration. Earlier fade/character animation is unmodified.

The user confirmed that EX has no English title. English removal is not a
requirement or pending investigation. The newly requested title-character
cut-in removal is distinct from MAP-weapon cut-ins and is not in this v1
candidate. Japanese stage-number/title and the original completion handshake
must remain. Existing legacy `english_subtitle_hidden: false` build metadata
is not evidence of an English feature or an outstanding task.

## Bounded checks and integration

`test_stage_title_plan.py BOOT.bin MAP_EFF.BIN` reads private originals, performs
pure in-memory transforms and prints facts/hashes. Passed:

- Whole original identities; EX dispatch, branch, delay, voice return and
  delay-slot preimages; root-child linkage and root completion handshake.
-90-instruction root walk; all14 branch destinations valid and finalhold not
  bypassed by a root branch.
- Exact14 BOOT +1 MAP_EFF changed bytes; all other bytes and sizes preserved.
- Four mutated-input rejections.
- Two actual EX delay-interpreter model cases (2/180), counters1/179, PCadvance,
  callee-saved registers and no load hazards. Callees/game/renderer not emulated.

This is a static/local synthetic check, not a cold boot, all-route trial, a
waveform test, or a save/load compatibility proof. Initial overlay enable bits
and eventual visible composition have not been observed at runtime.

Parent builder should obtain patches from original inputs, reconcile any BOOT
changes with other features through non-overlapping preimages, preserve original
ISO extent/sector structure, regenerate affected sector checksums, and verify
full embedded outputs. No dedicated image normalizer/resident code is needed.
