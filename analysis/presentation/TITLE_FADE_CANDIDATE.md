# EX title fade: unintegrated source candidate

部品単位の調査・契約・試験記録。初期の「candidate／未組込み／未確認」は当時または単体出力の範囲を指す。現統合版の仕様・配布・受入は[研究索引](../../docs/RESEARCH_INDEX.md)を参照。

This is a bounded feasibility result, not part of the generated media. EX has no English title according to the user; English removal is not a task. Conversation-window changes are excluded.

## Proven native operation

Original BOOT SHA256 is pinned in `title_fade_candidate.py`; original MAP_EFF is
also hash-gated. Main `70/46` dispatch `8011B1A8 → 800D3050` sets the palette
subtraction coefficient to 256, then subtracts the script operand. Operand load
is `800D319C`; coefficient update is `800D31CC`. Native `80058E30` subtracts that
coefficient from RGB components, so the decreasing ramp moves black toward the
original palette. Main `70/47`, dispatch `8011B1AC → 800D3244`, increases a
coefficient (`800D3324..800D3340`) and interpolates the original palette toward
black through `80058CD8`.

Candidate changes only speed operands 16→64:

- BOOT `80010C95`, within original `70/46/16` at `80010C93`.
- BOOT `80010CA7`, within original `70/46/16` at `80010CA5`.
- MAP_EFF `184C`, within original `70/47/16` at `184A`.

Those native ramps take 16 versus 4 coefficient updates. This is **not a
measured frame count or wall-clock duration**: original initialization,
palette processing, rendering and final cleanup remain. No shared handler is
changed; other callers keep their original operands. The native flags and the
title root's signal14 → titlevoice/audio wait → signal15 → cleanup0 → fade →
return sequence are unchanged. Existing stage-title changes occupy different
bytes, and this recipe remains original-input-only for sparse composition. It does
not change the existing TITLE_BOOT hash or write any media by itself.

## Authenticated title caller linkage

The queued effect63 at BOOT `80010C98` is linked to this title root.
Native `8009DAB8` reads queue ID at `8014E97E`, and returns the case5
relative-table offset. Four original-MIPS model cases (first/repeated effect,
one/multiple queue entries) select MAP offsets `12E`/`130`; both signed
relative entries target `751`. The call there targets `179A`. Seven original
setup choices converge at `1804`; subsequent route branches converge at
`1834`, which invokes the original title child. Exact preimages and destinations
are checked by the recipe, not inferred from a raw absolute table.

The two BOOT speed operands remain on the common path after all three
route background choices. MAP `184C` is the original title root's closing
fade after its completion/audio/cleanup handshake. No control-flow instruction,
wait, shared native handler, palette owner, completion flag or endpoint is
changed. Native synthetic execution verifies all four 16/64 increasing and
decreasing ramps reach identical endpoints and final flags/phases. Only the
number of ramp updates changes; no real-time timing claim is made.

Original-only `transformed_copy` is suitable for sparse composition: exactly
BOOT offsets `1495`, `14A7` and MAP offset `184C` change from16 to64. Parent
must reject overlaps with any other feature and retain original hash guards.
This is eligible for integration, not evidence of actual rendered output.

The title child contains 13 spawned jobs. Some handlers independently identify
stage-number tens/units, but this does not identify which remaining constant
sprites belong to the title-character cut-in rather than Japanese/title decoration. Suppressing
children from visual guesses or SRW3 offsets is not justified. The child E0
sequence `197E..19DF` performs palette copying, not the generic brightness-ramp
operation above; its delays are left intact.

## Checks and scope

`test_title_fade_candidate.py BOOT.bin MAP_EFF.BIN` verifies original identities,
dispatch/operand preimages, exact two BOOT bytes plus one MAP byte, unchanged
sizes, two wrong-input rejections, scalar 16/64 ramp endpoints/sequences, original native ramp execution with synthetic
zero palette memory, and four original native queue-dispatch cases.
These are source/scalar checks, not an emulator or actual-title rendering test.
No image decoding, TIM-reader retry, media writing, F-style window work, or
existing stage-title source/builder modification was performed.
