"""Historical pre-v5 EX executable specification, NOT the current MIPS contract.
Current bank3/838-byte runtime rules are in capture_component.py.
No media reader, image parser, external calls or original assets. Integration
must bind the original VM/StoreImage/DrawSync and bank lifetime observations.
"""
from dataclasses import dataclass

BOOT_SHA = '9cdc5cd2a63540d62a8f9c2edaa837eea6e06fb30580777a989f393f1e106f7b'
NATURAL_OPERANDS = (0x801C000F, 0x801C0534)
RECT = (832, 0, 86, 256)
DEST = 0x8018701C
BYTES = 86 * 256 * 2
SLICES = ((0x7DE6, 238), (0x64C0, 544))

@dataclass(frozen=True)
class Receipt:
    epoch: int
    operand: int
    authenticated_map: bool
    direction: int
    rect: tuple
    destination: int
    task_context: bool  # not interrupt context

    def admitted(self):
        return (0 < self.epoch <= 0xFFFFFFFF and self.authenticated_map
                and self.operand in NATURAL_OPERANDS and self.direction == 0
                and self.rect == RECT and self.destination == DEST
                and self.task_context)

@dataclass
class Capture:
    epoch: int = 0
    payload: bytes = b''
    captured: bool = False

    def invalidate(self):
        self.epoch = 0; self.payload = b''; self.captured = False

    def observe(self, receipt, original, draw_sync_zero, read_snapshot, current_receipt, raw_receipt):
        """Call original exactly once; preserve its return, then optionally capture.
        read_snapshot is a bound RAM reader, not a file/VRAM/TIM parser.
        The original operation itself supplies the observed runtime rect/dst.
        The whole adapter runs before VM reentry; no original-store replay.
        """
        self.invalidate()  # never leave last-map metadata armed
        result = original()
        if not receipt.admitted() or result != 0xD002:
            return result
        if draw_sync_zero() != 0:  # original SDK bounded timeout / queue fence
            return result
        if current_receipt() != receipt:
            return result
        if raw_receipt() != (receipt.epoch, RECT, DEST, 1, 0):
            return result
        parts = [read_snapshot(DEST + off, n) for off, n in SLICES]
        if any(len(p) != n for p, (_, n) in zip(parts, SLICES)):
            return result
        if current_receipt() != receipt:
            return result
        self.payload = b''.join(parts)
        self.epoch = receipt.epoch
        self.captured = True
        return result

    def ready(self, *, epoch, map_authenticated, glyph_roots_authenticated,
              renderer, task_pool_idle, queues_idle, owner_idle):
        """Layout admissibility only; NOT proof of visible glyphs/native execution.
        Offsets are independently verified EX renderer state8014B260 fields.
        Caller must separately authenticate exact no-active-task ownership.
        """
        r = renderer
        return (self.captured and len(self.payload) == 782 and epoch == self.epoch
                and map_authenticated and glyph_roots_authenticated
                and task_pool_idle and queues_idle and owner_idle
                and r.get(16) == 0x8018661C and r.get(2) == 64
                and r.get(28) == 0x8018E41C and r.get(32) == 0x8018D41C
                and r.get(90) == 0 and r.get(154, 0) >= 198
                and r.get(56, 0) >= 198 and r.get(6, 0) >= 198
                and r.get(224) == 96 and r.get(288, 0) >= 272
                and r.get(58, 0) >= 368 and r.get(8, 0) >= 368)
