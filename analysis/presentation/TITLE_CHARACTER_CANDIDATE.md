# EX stage-title character cut-in: drawing-only recipe

The user requested removal of the character cut-in during stage-title display.
This is separate from MAP-weapon cut-ins. EX has no English-title removal task;
conversation-window changes are excluded.

## Current two-byte change

Only MAP_EFF offsets `1A59` and `1C33` change from C3 to C4. Original BOOT and
MAP identities, command preimages, dispatch targets and job links are gated by
`title_character_candidate.py`. The recipe accepts original inputs only;
a higher-level bundle may compose its two independently verified byte deltas.

- C3 (`80059514`) sets task flag0x2, enabling drawing.
- C4 (`8005952C`) clears only flag0x2, leaving the task active.
- Renderer `800559C0`, specifically `80055A98..80055AA4`, draws only when
  `(flags & 3) == 3`; a task with activebit1 but drawbit2 clear is skipped.
- Scheduler `8005581C`, at `80055854..80055898`, checks only activebit1 before
  executing the script. Therefore hidden jobs retain their original operations.

All eight route-motion jobs converge on these two C3 sites. The first group
enters at `1A3A`, with aliases `1BE9`, `1BF2`, optional`1C8A` branching to`1A3F`.
The second enters at`1BFC`, with aliases`1C64`, `1C6D`, optional`1C95` branching
to`1C01`. Every draw-enable occurs after the original positive signal1 wait.
No later C3 is present in those bounded job paths. Other operations there modify
coordinates, descriptors, palette state or higher flags, not drawbit0x2.

## No initial visible frame

All eight F0 descriptors contain C011. Native creation ORs10 and40, producing
C051 (or C151 for the existing mirror choice). The initializer `800583C8`,
particularly`8005840C..8005841C`, clears drawbit2 then derives it from descriptor
bit0x20, which is zero. This also clears stale drawing on reused task slots.
C4 therefore keeps them hidden rather than hiding them after one rendered frame.

## Title and native coordination retained

Five other title/number jobs remain fully unchanged:
`1877→19EA`, `1894→19FE`, `18A7→1A15`, `18BA→1A26`, `18EA→1C77`.
Native FB11/1 and/2 derive stage-number tens/units from state+17; FB11/0 selects
a stage-specific descriptor from state+18. Their C3 draw-enables are unchanged.

All 13 original jobs are still created. No branch, wait, signal, palette copy,
palette blend, shared coefficient update, reading hold, voice policy or cleanup
is removed. Native timing remains, so hiding the cut-in does **not** also promise
to remove its coordination delay. Fade speed, if enabled, is a separate recipe.
The two deltas do not overlap stage hold, MAP-weapon suppression or fade operands.

## Earlier candidate superseded

The earlier four-byte root jump/synthetic-signal candidate is not used. It would
remove shared palette side effects. The initial claim that the final shared
coefficient is126 was based on one job and was insufficient: three/four
concurrent jobs execute the same FA03/FA04 sequence. This recipe avoids guessing
any endpoint by preserving every original job and global operation.

## Verification and limits

`test_title_character_candidate.py BOOT.bin MAP_EFF.BIN` passes30 actual-native
MIPS cases for C3/C4, initial drawbit clearing, renderer gating and scheduler
gating. It also checks all13 links, companion convergence, exact two changed
bytes, unchanged root creation/signal waits, and rejection of altered originals.
These are source/limited native-model checks, not whole-game execution.

The route-motion job partition is source-confirmed; its character-only visible
composition has not been independently decoded or runtime-tested. The user
reported the stage-title character cut-in, and the target jobs are distinct from
stage-number/title descriptor jobs, but final visual behavior remains subject to
runtime verification. No TIM reader, image decoder or asset normalization was
used. This source change itself performs no media generation or Drive upload.
