# Optional EX first-attempt diagnostics (v2)

This is an opt-in observation build, not a gameplay change. `diagnostics=False`
emits no instrumentation; existing guards and original game effects are retained.
Helper: `diagnostics.py`, entry `8020D200`, limit `8020E000`.
Private record: `8021F000..8021F100`; cold initialization must zero all256 bytes.

## Lifetime and ABI

Only a fully authenticated □ press accepted by the existing issuer starts the
record. The first accepted attempt owns it until cold initialization. Failed
pre-accept input is deliberately not logged. The first rejection freezes all
fields; later idle input, requests, root changes and successful work cannot erase
it. A native-commit handoff marks status2 and stops further recording; this means
handoff, not proof that original commit or gameplay finished correctly.

The helper and call macro preserve all original integer registers, ra and sp;
HI/LO are untouched. They write only private diagnostic RAM and temporary stack.
No input bit, guard, receipt, game variable, renderer or game data is changed.
Caller/branch/load delays remain explicit. Snapshot owner+A0 is read only for
`80000000 <= owner <= 801FFF5F`; otherwise FFFFFFFF is recorded.

## Record (little-endian u32 offsets)

0 magic47445845 (`EXDG`);4 version2;8 status0inactive/1accepted/2native-handoff;
12 latest stage;16 first rejection stage (0none);20 control generation;
24 VM operand;28 VM depth;32 callback153C4C;36 rendererB260 flags;
40 rendererB270 pool;44 graphicsD710;48 graphicsEBC8;52 owner33C4C;
56 owner+A0 byte orFFFFFFFF;60 captureAUTH;64 captureCAPTURED;
68 captureEPOCH;72 captureBASE;76 result4018 flags;80 result4020 flags;
84 control phase;88 display-receipt phase;92 snapshot-published1;
96..159 all16 VM-prefix words;160..203 exact first-failure B8 operands:
descriptor table, palette table, descriptor-bank0 start, palette-bank3 start,
descriptor-bank0 count, descriptor total/capacity, palette-bank3 count, palette
total/capacity, shared-image base (11 u32). 204..255 reserved zero.
Version1 did not record these B8 operands; its160..255 bytes remain reserved.

A reader must require magic/version and published1 before treating rejection
snapshot fields as valid. Progress-only records have no rejection snapshot.
This is a synchronous observation, not an atomic multi-threaded trace/checksum.

## Stage / first-rejection codes (hex)

-12 accepted □;13 pending accepted request canceled by another prompt sample.
-21 calculation pre-owner;22 original calculation return;23 post-owner;
 24 command pair;25 receipt availability.
-B1 prepare header/prefix;B2 callback;B3 renderer flags/pool/count/queuedcount;
 B5 graphicsD710;B6 graphicsEBC8;B7 owner bound/flag;
 B4 task pool/queue ownership;B8 metadata banks/capacity;
 B9 full-bank authentication;BA capture readiness;BB commands;
 BC actors/links/raw records;BD result classification;31 prepare accepted.
-41 D0 phase/admission;42 D0 owner/receipt;43 D0 commands;
 44 D0 result flags;45 D0 selected.
-51 commit ownership;52 display step;53 handoff to original commit.

First rejection stores the latest stage. Shared preflight may run again at
lease start; its actual guard stage is retained. Low-level terminal faults use
the latest stage rather than inventing a precise cause. A D0 progress marker
alone does not prove this was the target D0 branch; its owner checks follow.

## Verification

`python -B analysis/battle-skip/test_diagnostics.py` executes the emitted helper
and call macro with synthetic RAM: all-register ABI, load delays, ignored
pre-accept events, first attempt, first rejection freeze, later-event immunity,
bounded owner dereference, prefix snapshot, cold reset and disabled emission.
Existing component suites remain applicable with diagnostics off. Independent
review additionally compared off-mode emitted components against the preserved
v2 feature baseline. These checks are not game runtime verification.

## Optional bounded CPU metadata observation

`metadata_diagnostics.py` is diagnostic-only code at `8020E000`, mutually
exclusive with the optional index adapter. It does not capture VRAM pixels or
change gameplay/renderer state. Runtime storage is `80220000..8023E100` within
main's `80220000..80250000` reservation, zeroed at cold initialization.

Five slots of `6000` hex bytes follow a256-byte global header: latest PRE,
latest POST, frozen PRE, frozen POST, first-failure CURRENT. PRE observes the
accepted natural81/1D00 call immediately before the original handler, after its
capture epoch increments; POST observes the common finish path after the
original handler and subsequent existing checks. POST can report an unsuccessful
capture. Every PRE increments global call sequence+8; each slot records it+60.
Only first-failure freezes the last pair and records current metadata. Later
natural calls cannot overwrite the frozen observations. A missing or mismatched
pair remains explicitly unavailable/uncorrelated, not invented as current.

Global+0 publishes `464D5845` (EXMF) last, +4 version1, +8 sequence. Each slot:
+0 ready `444D5845` (EXMD) last; +4 version1; +8 phase1/2/3;
+12 capture epoch; +16 VM operand; +20 captured MAP base;
+24 descriptor pointer; +28 descriptor capacity; +32 palette pointer;
+36 palette capacity; +40 invalid bits1descriptor/2palette;
+44 capture AUTH; +48 CAPTURED; +52 copied descriptor bytes;
+56 copied palette bytes; +60 call sequence. Other header bytes stay zero.

Slot+100 holds the full520-byte CPU renderer registry starting8014B260.
Slot+400 holds at most1024 descriptor rows of14 bytes, and slot+3C00 at most4096
palette-reference words of2 bytes. These are CPU metadata, not pixel buffers.
Actual allocation capacities from registry+6/+8 determine copied lengths.
Pointers must be2-byte aligned and the complete interval within the original
2MiB RAM; oversized or invalid intervals publish the error bit and zero copied
length, never an unchecked read. Empty tables are allowed. Bytes beyond copied
length may be stale and MUST NOT be interpreted.

Main must call `diagnostics.emit(metadata=True)` and
`capture_component.emit(..., diagnostics=True)` and include the metadata helper.
The compact published flag is set only after the metadata freeze completes.
The disabled capture emitter and `metadata=False` compact emitter remain
byte-identical to their preceding versions. Synthetic tests exercise actual
emitted MIPS, full-register preservation, delay hazards, bounds, exact copies,
call pairing and immutable first failure; they do not prove game runtime behavior.
