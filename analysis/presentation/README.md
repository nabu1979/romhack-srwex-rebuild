# EX presentation applicability and local candidate

部品単位の調査・契約・試験記録。初期の「candidate／未組込み／未確認」は当時または単体出力の範囲を指す。現統合版の仕様・配布・受入は[研究索引](../../docs/RESEARCH_INDEX.md)を参照。

Status: read-only original-media investigation plus pure in-memory candidate tests. No EX media or game code has been modified or executed.

## Original opening structure

- BOOT SHA256: `9cdc5cd2a63540d62a8f9c2edaa837eea6e06fb30580777a989f393f1e106f7b`.
- Original display callback: `800E338C..800E352C`, 416 bytes, SHA256 `8451f8289ce35f4bb626e27a61402f2d40d9a0bfbda7a1bbe797aabf720ce36d`.
- Task table slot `8011B884` points to this callback; A2/01 handler `800E9508` loads it and registers task15 through `80062858`.
- EX startup `8004D598` establishes GP=`80133C00`. Callback uses GP+314 render pointer, +374 visual pointer, +368 current thread. Input pressed/held=`8014D6F2/F4`. These are EX observations, not SRW3 relocations assumed by a constant delta.
- A2/00 initializer `800E1C70` dispatches modes 11/12/13 to the three opening controllers. Mode34 is unrelated and must not receive acceleration.
- Modes11/12/13 load Z_SMAP archive entries40/43/45. The controller helper `800E3D90` copies the 8192-byte script controller to `8016A818`, then initializes 16 thread records. Thread15 waits one tick, then tests mask0820 and branches through the existing cleanup signal.
- Normal input operand pointers for the three scripts are `8016B397`, `8016B488`, `8016B10F`. They are the copied controller base + thread15 offset +4 (opcode already consumed), not the temporary decoded asset locations.
- Scenario sections have 7/7/6 targeted narration requests, group379 clips65–84. Their route names and audible content have not been independently observed; these are static command paths, not an audition.

## Narration candidate

`prologue_plan.py` accepts only exact original E_SCE SHA. It validates each 3-section signal branch table, each voice request, original one-tick polling return, and original voice-stop/task cleanup. Twenty low-byte branch displacements can bypass the five-byte narration request while landing on the existing return branch. Original BGM setup, text assets, full-skip logic, and cleanup bytes are not altered.

The pure transform changes exactly20 bytes. Candidate scenario hash: `f80ed29d5d46b2e25be8a7b2ab37b396a661e301c4e0b0dc28247da3c7f071c1`. This candidate has not been written to media.

## R1 candidate emitter

`prologue_callback.py` emits440 bytes at an explicit high-RAM integration address. Its default `80206000` is a testing placeholder, **not an allocated owner or installed address**. Integration must select a disjoint reviewed allocation and change the task table pointer only after bank probe, core CRC, instruction-cache flush and exact original preimage checks. Keep the original416-byte callback intact for fallback.

The extra updates require: R1 held, neither START nor circle pressed/held,16 active thread records, no pending signal, one of the three exact normal-input operand pointers, and remaining budget. Maximum is6 updates per callback. Original baseline is one update; do not describe this as measured3x EX speed. Signal ends further updates immediately, and rendering happens once. All original calls use EX-resolved targets. Other controller PCs, including mode34, take one update.

`test_prologue_callback.py` uses the existing self-authored SRW3 minimal MIPS-I model copied and pinned under `implementation/loader/mips_model.py`; it includes branch/load delays and stubbed original callees.26 synthetic cases pass: three normal-input states, R1 on/off, skip conflicts, signal after updates1/2/5, unknown PC,15-thread exclusion, callee-saved/stack preservation and no model load hazards. It is not game execution or a complete renderer test. The test uses only that in-repository model and its own emitter; no sibling SRW3 workspace is required.

## Stage-title differences / next boundary

EX BOOT has the analogous stage-boundary script around `80010C8D` (`81/12` with selector98), followed by map draw flag and title sequence. A second selector97 precedes it. Only the tail from `80010CA2` matched an unchanged16-byte SRW3 fragment; this does not establish title timing or mode semantics. EX MAP_EFF is53,826 bytes vs SRW3 53,889; the SRW3 title offsets do not have matching adjacent24-byte windows in EX. Do not transplant these bytes. The user confirmed EX has no English title; English removal is not a task.

Next bounded step: independently identify title-character cut-in ownership within the EX title flow, preserving Japanese title/number and completion. This is separate from MAP-weapon presentation. No sprite decoding or asset normalization is needed for that control-flow analysis.
