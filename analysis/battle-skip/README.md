# EX battle-skip control candidate (uninstalled)

部品単位の調査・契約・試験記録。初期の「candidate／未組込み／未確認」は当時または単体出力の範囲を指す。現統合版の仕様・配布・受入は[研究索引](../../docs/RESEARCH_INDEX.md)を参照。

This source emits only native input issuers, a calculation receipt wrapper and a D0 branch gate for
EX original BOOT SHA-256
`9cdc5cd2a63540d62a8f9c2edaa837eea6e06fb30580777a989f393f1e106f7b`.
No media patch, runtime installation, HP display, or playable
battle-skip deliverable is produced here.

## Original route retained

- Original `89/04` at `8008D6DC` is called exactly once. The wrapper checks
  operand `80011E66`, bounded captured depth/prefix, generation, return `6001`,
  and a separately established admission receipt.
- At original `800B35C0` (after original `800B3C24` test), the gate accepts only
  operand `80011E68`, the same prefix, a live generation and calculated receipt.
- Unknown result flags fall back. Initially both result halfwords must belong
  to `{0,1,2,3,6,7,10,11,14,15}`. This is deliberately not a named-ability map.
- Acceptance chooses original true continuation `800B35C8`; rejection replays
  original `v0 == 0` choice to `800B35D8` or `800B35C8`.
- Original transient condition helper/F0 then bypasses three original commands
  at `80011E6F..80011E79`, rejoining `80011E7A`. No persistent flag is changed
  by this component. Shared postlude and EX commit are not hooked.
- Original conditional `89/0E` resource/state writes remain available under
  their original conditions; the component never directly adjusts unit data.

## Receipt ABI and unresolved input integration

Private state is 96 bytes: phase at 0 (0 idle / 3 pending / 1 calculated), depth
at 4, sixteen return-address slots at 8..71, nonzero generation at 72, admission
receipt exactly 1 at 76. Input snapshots are selected remap at 80, expected counter command at 84, role at 88, and primary command at 92. Actual commands must match after native calculation and at D0. Depth 1..15 is a bounded buffer contract, NOT a claim
that all such EX callers are authentic. Full captured prefix must match.

**A prefix equality check does not establish caller authenticity.** Installation
is prohibited until independent gameplay admission verifies valid ordinary
actor/recipient/resource structure and original ability-result compatibility.
The issuer now verifies exact native prompt, known terminal caller, menu
ownership, mapped release/press transition, and absence of synthetic
confirmation; captures the full bounded caller prefix; cancels on next sample.
Root-reset callback is emitted but must be wired by the verified loader.
Admission at offset76 is not a bypass of those
checks and must never simply be set by a loader.

Implemented native adapters based on the verified EX contract:
- Player sample `800647B4`: displaced `lui/lw` restores operand access; original
  `a1=0` selects mapped input `8014D704` into `a0` before this site.
- Enemy sample `800638A8`: original `s3 | v0`, with `v0` sourced from synthetic
  input halfword `80133F7C`; mapped normal bank `8014D702`.
- Original confirm test is bit `20`; bit `80` alone is not accepted as a global
  user request. The source/menu/caller checks remain necessary.
- Known player caller returns `8001138B`/`800112A3` and enemy call return
  `8001743F` are static clues, not proof of an entire valid prefix.

Neither source/menu globals nor cancellation flow is imported by offset-diff
from SRW3. Unknown caller/depth/classification must remain original behavior.
The issuer clears admission on release, acceptance and cancellation; input alone
cannot cause a skip. Gameplay admission and HP display are supplied by the separately reviewed EX result-display component.
Standalone emitters must not be installed without the authenticated result-display APIs and verified loader/root initialization. The private integrated builder now supplies those candidates; runtime is still unverified. State must initially be zero;
generation wrap is rejected rather than reusing a token.

## Synthetic tests

Run `python -B analysis/battle-skip/test_control_component.py` and
`python -B analysis/battle-skip/test_input_issuer.py`.
The host MIPS-I model includes branch and load delay behavior. Tests check
bounded prefix matching, accepted/rejected flags, no-token/admission fallback,
original branch preservation, single original-calculation stub call, register
preservation, and writes confined to owned receipt/stack memory. These are
component tests, not original game execution or EX ability-equivalence proof.

Emitter addresses are explicit arguments; test addresses are synthetic and
must not be taken as an allocated final loader layout. No binary is persisted.

## Separate display receipt / lifecycle candidate

`control_component.emit(base,state,receipt=...,prepare=...)` now requires an
explicit separate display receipt and prepare API. There is no permissive
placeholder implementation of gameplay admission. Prepare is called only after
original calculation6001 and authenticated input generation/prefix. Wrapper
seeds header and calls `prepare(a0=control,a1=receipt)`; only return1 permits
admission. The callback may write payload+76..255 only and must not lease renderer
or mutate gameplay state. D0 marks the separate receipt selected before consuming
input; a copied receipt is required because the input buffer can later rearm.

Header: phase+0, generation+4, base-depth+8, sixteen prefix words+12..75.
Phases: 0empty,1prepared,2shortpath,3leased,4restored,5consumed,6fault.

`lifecycle_component.emit(base,receipt,step,control_state)` emits commit and root
entry adapters. Commit authenticates `80011F05`, base-depth+1<=16, full prefix and
extra return`80011EA0` both before and after `step(a0=receipt)`. API returns:
- 0: wait; receipt must remain2 or3. Return0 to original VM dispatcher.
- 1: restored; receipt must be4, then mark5 before original commit once.
- 2: proved pre-lease rejection; receipt must still be2, then mark5 and commit.
- 3/unknown/inconsistent ownership: fault6, no original commit or foreign restore.

This differs deliberately from treating any display error as a successful skip.
A consumed transaction cannot call original commit a second time. The native
input issuer with explicit `receipt=` clears only inactive1/5 on a newly
**authenticated** prompt; active2/3/4/6 is not silently discarded.

Root adapter exactly replays original `80062950` LUI/LW and resumes`80062958`.
It cancels input and clears only inactive prepared/consumed receipt. Active state
is marked fault6, retained without lease rollback, before the original root
continues. Unexpected root replacement during a display lease remains a safety
fault, not a completed display or proven recovery.

The EX dispatcher branch at`80062BF8` takes v0=0 directly to`80062E48` function
restore/return, without advancing the script operand. Source verification and
stubbed MIPS tests cover this cooperation contract; the real game is unexecuted.

Reserved candidate extents (all APIs remain explicit parameters):
- lifecycle80200000..80200800: 1396B
- input80200800..80201000: 1432B with display-receipt binding
- control80201000..80202000: 2416B
- control state80216000..80216060; display receipt80216100..80216200

`test_lifecycle_component.py` checks wait/drain/reject/fault/generation/caller/
root transitions. `test_handoff.py` composes input→calculation→D0→shared-postlude
marker→wait→restore→commit→next-prompt at base-depth15/nested16, proving one
calculation and commit **stub** call. Display and gameplay admission stubs are
not shipped/installed as functionality. They do not establish EX ability safety.

Consumed phase5 authenticates the old operand, full nested prefix and generation.
Only that exact duplicate yields without another original call. An unrelated
commit clears the inactive tombstone and tails original; phase6 remains a fault.
Original-tail v0 is saved/restored separately from the mandatory wait return0.

EX command-specific gate: primary must be an ordinary index below FB; counter may additionally be FC or FD, or FB only with its entire eight-byte result empty. Only those counter commands normalize primary result mode20/30, and they require the counter result flags and both damage halfwords to be zero. Original result bytes are never changed; all other unknown classifications retain the original path.
