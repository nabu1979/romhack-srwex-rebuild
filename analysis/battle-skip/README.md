# EX battle-skip control candidate (uninstalled)

This source emits only a calculation receipt wrapper and a D0 branch gate for
EX original BOOT SHA-256
`9cdc5cd2a63540d62a8f9c2edaa837eea6e06fb30580777a989f393f1e106f7b`.
No media patch, runtime installation, input adapter, HP display, or playable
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

Private state is 48 bytes: phase at 0 (0 idle / 3 pending / 1 calculated), depth
at 4, up to eight return addresses at 8, nonzero generation at 40, admission
receipt exactly 1 at 44. Depth 1..8 is a bounded buffer contract, NOT a claim
that all such EX callers are authentic. Full captured prefix must match.

**A prefix equality check does not establish caller authenticity.** Installation
is prohibited until the original input issuer independently verifies exact
native prompt, caller ancestry, menu ownership, mapped release/press transition,
no synthetic confirmation, valid ordinary actor/recipient/resource structure,
and prompt/root cancellation. Admission at offset44 is not a bypass of those
checks and must never simply be set by a loader.

Verified input observations, not implemented adapters:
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
The stage is **not installable** until these dependencies are supplied.

## Synthetic tests

Run `python -B analysis/battle-skip/test_control_component.py`.
The host MIPS-I model includes branch and load delay behavior. Tests check
bounded prefix matching, accepted/rejected flags, no-token/admission fallback,
original branch preservation, single original-calculation stub call, register
preservation, and writes confined to owned receipt/stack memory. These are
component tests, not original game execution or EX ability-equivalence proof.

Emitter addresses are explicit arguments; test addresses are synthetic and
must not be taken as an allocated final loader layout. No binary is persisted.
