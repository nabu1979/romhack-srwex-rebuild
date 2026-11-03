# EX natural HP metadata capture contract

部品単位の調査・契約・試験記録。初期の「candidate／未組込み／未確認」は当時または単体出力の範囲を指す。現統合版の仕様・配布・受入は[研究索引](../../docs/RESEARCH_INDEX.md)を参照。

Current v6 additionally retains a full authenticated CPU script snapshot at80250000, with a separate render base/epoch. SOURCE_BASE+36 remains the original lowRAM discovery address. Natural capture checks original fullCRC before/after copy and private fullCRC before atomic publication; public display validators accept only the exact reserved private base and matching epoch. Original staging RAM may be reused afterward. This is CPU script data, not image/SDK destination relocation.

Prior v5 repair: descriptor bank3 start0, not bank0, is authenticated. Natural POST captures the original 782 bytes plus zero-display rows1..4 (56 bytes), total838. All21 required descriptor +12 chain fields must be zero; unrecognized chains fall back. Exact pointers, registered extent and capacity are checked before publication. The pre-v5 host contract below is historical and is not the current runtime authority. See `capture_component.py` and `../../docs/SKIP_RUNTIME_FINDINGS.md`.

Status: emitted MIPS candidate with executable synthetic models, integrated by the private builder. No game run, TIM extraction, or asset payload is stored in Git. The earlier host contract is a separate specification, not the deployed hook.

## Original path authenticated in EX

Original BOOT SHA-256 is pinned in `capture_contract.py`. Main dispatch entry
`80117984` calls `8009DA68` for81; its table `8011A7F8` entry1D at`8011A86C`
points to`8009F068`. Original MAP_EFF contains81/1D/00 at000E and0533.
The subcommand operand pointers are consequently801C000F and801C0534 only
when this exact authenticated MAP_EFF owns the801C0000 bank.

`8009F068` constructs rectangle(x832,y0,width86,height256). Operand byte1=0
calls original StoreImage800FEAD0 with destination8018701C; nonzero instead
calls LoadImage800FEA70. These SDK identities were verified from their own
BOOT diagnostic string references, not imported title offsets. The function
returnsD002 in both cases. A capture adapter must preserve that return and the
VM operand, call original exactly once, and must not invent repeated VM entry.

## Completion

StoreImage dispatches through SDK table80122718 and queue80100638. The raw
readback routine801002A4 may initiate DMA2 before returning; therefore copying
RAM immediately after the StoreImage call is unsafe.

Original DrawSync800FE7C4 dispatches through table+60 to80100C98. With argument0,
it waits for producer80122888=consumer8012288C, DMA2 CHCR bit01000000 clear,
and GPUSTAT bit04000000 set. It uses its existing timeout80100E08 and returns-1
on failure; only0 proves its completion fence. Argument1 is a nonblocking poll
but yielding a capture across frames requires additional source-buffer ownership
proof. Preferred narrow candidate is original DrawSync(0) immediately after the
natural original handler returns, before any VM reentry or game task resumption.
No new image transfer, renderer task, combat calculation or commit is requested.
Only map-task context is admissible; interrupt-context calls are not.

## Original decoder bounds (independently read)

EX renderer state is8014B260. Init800D77B4/800D7FA8 passes taskpool8018661C,
descriptor table8018E41C and palette table8018D41C. Descriptor deletion800587CC
uses14B records, table state+28, bank starts+90, bank counts+154 and total+56.
Palette installer800588F4 uses halfword records, table+32, bank starts+218,
counts+282 and total+58. Palette lookup80058FB4 uses group30's bank3 start+224.

The captured slices are782B total:
- snapshot+7DE6,238B: descriptor indexes181..197 (17*14B).
- snapshot+64C0,544B: palette indexes96..367 (272*2B).

These coordinates follow original EX readback and EX table arithmetic, but do
not establish that the desired content exists in every game state. The capture
flag only records authenticated provenance and completed transfer, not display
readiness. Display admission additionally requires exact current map/epoch,
original glyph-root authentication, expected original table pointers, matching
bank layout/counts/capacity, idle renderer/taskpool/queues and correct owner.
Current contract deliberately requires enough original bank0 and bank3 entries
to cover both copied spans; this can conservatively reject a different layout.
Do not weaken those bounds simply to make a capture pass.

## Epoch / cancellation

Integrator must invalidate at every map-bank load/unload, map-root reset,
cancel/restart and bank-ownership change before admitting a battle. Beginning
any new snapshot also invalidates. Fence failure, changed receipt, unexpected
original return, missing snapshot or failed layout validation leaves readiness
false and must preserve normal battle behavior. A synchronous observer avoids
intervening main-VM reuse, but interrupts and load/cancel lifetimes still require
integration's exact generation receipt. No unconditional cross-map readiness.

First-skip availability is conditional on either natural snapshot path executing
and passing these guards before the first combat. This has not been runtime
verified. There is now a finite original-runtime capture route, so an offline
savestate need not be requested merely to obtain782B. A fixture may still be
needed if actual original layout guards reject or visible rendering differs.

`test_capture_contract.py` tests the host specification using synthetic bytes
and callbacks, not emitted MIPS or game code. It checks exactly-once original
calls, preserved return, bounded-fence failure, generation/operand/rect/destination
admission, source ranges, and restrictive readiness gates. Original gameplay
memory is not written by the model.

## Critical raw-success receipt (required, not optional)

Further audit found the queue's immediate path discards raw callback failure,
and the original VM handler always returnsD002. A timed-out raw readback may
reset queue/DMA so a later DrawSync can return0 over stale data. Thus a fence
alone is **insufficient**, and the host specification was corrected.

`capture_component.py` emits an **unwired** candidate at80205000 (limit4KiB),
private state80219000 and payload80219100. A second pass-through observer binds
SDK callback slot80122734, whose original value is801002A4. While armed only,
it checks actual rect/destination, preserves original raw return, and records
exactly one successful raw callback in the same epoch. Failed, missing or
multiple matched transfers reject capture even if the later fence returns0.
The observer adds no GPU job and always calls the original raw function once.
Immediate and deferred callbacks are both covered by the synthetic MIPS test.

Original ResetGraph's80122718 reference at800FE4A0 is only a diagnostic printf
argument; its zero-fill starts80122760, not the callback table. Nevertheless
capture checks active SDK table pointer80122758=80122718 and the raw callback
slot still pointing to its observer before arming. It never rewrites lost slots.

Integrator must still wire authenticated bank generation. Original pool/
descriptor initialization800541B8 and palette initialization8005442C are
candidate metadata invalidation boundaries; generic VM-root reset is not a
license to invalidate or reauthorize metadata blindly. The component exports
`invalidate` and `authorize(nonzero_epoch)` but **does not autonomously authorize
any bank**. They are not installed anywhere. Generation reuse/wrap and all
actual map-bank write paths are integration responsibilities. Call-site wrappers
must preserve original arguments including stack arguments when later added.

The synthetic emitted-MIPS model checks30 scenarios including raw failure,
missing/duplicate receipts, immediate/deferred completion, lost callback binding,
epoch change, output bytes, preserved original v0/v1, callee-saved registers,
stack/GP, and explicit load/branch delays. Original SDK/VM are authored stubs:
this is not game execution, and no original low-RAM game stores are introduced.

## Current runtime-authenticated candidate (supersedes external authorize API)

The final emitter API is `emit(bank_crc32, critical_words)`, both mandatory.
`reference_spec(map_eff)` computes them from exactly53826B; its caller must first
verify the original file SHA and exact target transformation recipe. Reference
words and emitted code/data remain private build artifacts, not committed assets.
All critical ranges are mandatory and cover complete gauge/number/zero scripts
plus both natural capture contexts. The code reserves2344B within80205000..6000.

The static fact that MAP_EFF always loads at801C0000 is NOT established. Instead,
`bank_valid` fingerprints the actual53826B at that candidate address using
CRC32 and checks every critical word exactly. Incorrect base, absent data, or
changed data fails closed to original behavior. CRC32 is an accidental-corruption
consistency check, not cryptographic authentication or whole-bank byte equality.
It is tied to input SHA and build recipe outside the game. Full checks run before
natural capture, after the raw-success/GPU fence, and at display prepare/prelease.
Exported `roots_valid` checks critical words without CRC for active display steps;
it does not imply whole-bank identity on each frame.

`authorize` has been removed. A successful bank check allows a fresh private
capture generation; the counter increments once and never wraps. AtFFFFFFFF,
new capture remains disabled until cold initialization. `invalidate` clears
valid/armed/receipt state but preserves that counter; only `cold_init` resets it.
No global renderer mutation hooks are added. Display must pin and recheck the
captured generation as well as its own current layout/ownership predicates.
Captured immutable source bytes are not mistaken for the currently reused
renderer tables. Missing valid capture or layout mismatch retains normal combat.

31 emitted capture scenarios pass with authenticated-bank stubs, followed by
actual emitted CRC execution over a full synthetic53826B bank: matching bank,
critical-root mismatch, and noncritical mismatch. Cold initialization versus
ordinary invalidation counter semantics also pass. These are synthetic model
checks, not an emulator or actual EX execution. The older host-only
`capture_contract.py` records the intermediate externally supplied-receipt model;
`capture_component.py` and its test are the current integration interface.

## Narrow same-bank reload invalidation

The current component is2448B and also exports `file_load` at802055B8. Exact
original EX entry8005228C begins `addiu sp,sp,-40` (27BDFFD8) and
`addu t3,a1,zero` (00A05821). It masks file ID to the low byte at800522B4.
The independently identified whole-file ID22 decimal (16h) is MAP_EFF.
A two-word J/NOP adapter observes this original entry, invalidates state4..32
on that ID before the original request (even if the request later fails), and
preserves the generation counter atstate0. Other file IDs do not invalidate.
It restores all incoming registers and stack arguments, replays exactly the two
displaced instructions, and resumes80052294. No global renderer interception
is used. Existing loader/music hooks do not overlap these two words.

Seven synthetic ID/flag/ABI/stack-argument cases verify the adapter, including
flagged2016h/8016h and distinct ID22h. This observes the proved whole-file load
path; it is not a claim that every possible future writer to candidate memory
is known. Runtime bank/critical comparisons and natural-capture generation
checks remain required. There are still no media writes in this component task.

## Reviewed clone length variant

`reference_spec` now accepts only53826B (original length) or53859B (the reviewed
33-byte appended cut-in clone recipe), and returns `bank_bytes` alongside CRC
and critical words. `emit(bank_crc32, critical_words, bank_bytes=53826)` rejects
all other lengths and fingerprints the supplied allowed length, including the
appended bytes. Critical ranges are unchanged. The caller still authenticates
the exact input SHA and approved transformation recipe; length alone authorizes
neither a different file nor an arbitrary extension. No media operation is added.
