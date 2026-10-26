# EX: title exit without full-map blackout

User request: remove the blackout at stage-title completion, erase only the title and return to the map. Conversation windows and unrelated fades remain original. This recipe is independent of the SRW2 addresses; both original EX inputs are SHA-authenticated through the existing EX title/fade plans.

## Minimal change

- MAP_EFF `184A..184C`: original `70 47 10` → `03 02 00`.
- BOOT `80010CA5..80010CA7`: original `70 46 10` → `03 02 00`.

Native main-VM03 at `80062E60` adds signed16 to its operand pointer and returns F000. The dispatcher entry `80062E28` clears the phase word `80133EB0` before fetching the next opcode. These branches therefore skip only their three-byte fade commands, without leaking the previous fade phase or changing command sizes.

The previous v7 16→64 speed recipe owns only the last byte of each of these commands. Integration must explicitly supersede just those two owned operand changes, with exact old value64 checks, rather than permit arbitrary last-writer-wins overlaps. The entry fade at `80010C93` retains its v7 speed64; later fade at `80010CD7` remains native.

## Original EX cleanup is preserved

The EX root ending `19E1..19E9` sends signal14, waits15, sends3 and0, then terminates. All title jobs, their native signal3 completion gates, palette operations and timing remain. Main `1840..1849` waits14, runs its original title-voice/audio-completion path (with the previously approved voice suppression), signals15, and waits0. Only then would47 darken the whole screen. The return08 at184D is unchanged. Japanese title/number rendering and the existing two-byte title-character suppression are unaffected.

The original return caller at `80010C9D` returns from its helper, turns map drawing on, executes46 and then begins resource processing at `80010CA8`. Original46 already completed to bright before that processing. Removing the preceding47 and this46 leaves the same bright state at that boundary; no resource load, SDK fence, restoration command or initialization is omitted or moved. Later46 at10CD7 remains and has a palette-write-free fast path when already bright.

## Native-model evidence and limits

`test_title_exit.py BOOT.bin MAP_EFF.BIN` executes actual original EX MIPS words using the existing synthetic model:

- both branch-to-next sites and the original F000 phase-reset/fetch path;
- 12 RGB subtraction endpoint cases;
- complete native47→46 sequences for step16 and64, with populated synthetic palette memory;
- already-bright46 returning6002 in one call with no palette stores;
- exact six changed bytes, original input rejection and unchanged cleanup/return/resource sections.

Native update counts including setup/finish are17/18 calls for47/46 at16,5/6 at64; these are not measured frames or wall time. Palette drawing, SDK execution, resource transitive behavior and real stage appearance are not emulated. Actual no-blackout appearance remains a user runtime check. No source asset bytes, pixels, media or game binary are stored in this document or recipe.
