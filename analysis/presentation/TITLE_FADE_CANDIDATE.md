# EX title fade: unintegrated source candidate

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
bytes, but composition has not been integrated or approved; the existing
TITLE_BOOT hash remains untouched.

## Remaining applicability boundary

The two BOOT fades surround a queued effect63 (`81/03/00/3F/00` at `80010C98`)
and a native subroutine. The known MAP title root begins at `1834`. The original
effect enqueue and dispatcher were inspected, but a fully authenticated
queue63-to-title-root caller chain has **not** yet been completed. Consequently
this candidate must not be described as a verified complete title pre/post
fade implementation or silently added to a build.

The title child contains 13 spawned jobs. Some handlers independently identify
stage-number tens/units, but this does not identify which remaining constant
sprites belong to the title-character cut-in rather than Japanese/title decoration. Suppressing
children from visual guesses or SRW3 offsets is not justified. The child E0
sequence `197E..19DF` performs palette copying, not the generic brightness-ramp
operation above; its delays are left intact.

## Checks and scope

`test_title_fade_candidate.py BOOT.bin MAP_EFF.BIN` verifies original identities,
dispatch/operand preimages, exact two BOOT bytes plus one MAP byte, unchanged
sizes, two wrong-input rejections, and scalar 16/64 ramp endpoints/sequences.
These are source/scalar checks, not an emulator or actual-title rendering test.
No image decoding, TIM-reader retry, media writing, F-style window work, or
existing stage-title source/builder modification was performed.
