# SPDX-License-Identifier: MIT
"""Isolated EX map-start index ownership candidate; no patcher or game emulator.

Only models whether a future native adapter may substitute its *own* 24-byte
index array. Original payload reads, consumers, decoder and GPU paths remain.
A passing model does not authenticate installed MIPS hooks or runtime timing.
"""
from dataclasses import dataclass

START = 0x80010BCD
END = 0x80010C02
FILE_ID = 17
FILE_LENGTH = 3008393
LBA = 212750
MAX_DEPTH = 15
PAIR_INDICES = (179, 180, 181)
PAIRS = ((2261919, 2286502), (2286498, 2301672), (2301668, 2305573))
INDEX_POINTER_SLOT = 0x80116DF4
STAGING = 0x801C0000
HEADER_PAIR_OFFSET = 179 * 8


def require(value, message):
    if not value:
        raise ValueError(message)


@dataclass(frozen=True)
class Context:
    root: int
    depth: int
    prefix: tuple[int, ...]

    def valid(self):
        return (0x80010000 <= self.root < 0x80200000 and
                0 <= self.depth <= MAX_DEPTH and
                len(self.prefix) == self.depth and
                all(0x80010000 <= pc < 0x80200000 for pc in self.prefix))


@dataclass(frozen=True)
class FileIdentity:
    file_id: int = FILE_ID
    length: int = FILE_LENGTH
    lba: int = LBA
    original_index_pointer: int = 0xFFFFFFFF

    def valid(self):
        return self == FileIdentity()


@dataclass(frozen=True)
class FillReceipt:
    """Original synchronous header read completion, not queued acceptance."""
    context: Context
    identity: FileIdentity
    generation: int
    result: int = 0
    index: int = 189
    old_pointer: int = 0xFFFFFFFF
    shift: int = 3
    format: int = 3
    destination: int = STAGING
    pairs: tuple[tuple[int, int], ...] = PAIRS


class IndexScope:
    def __init__(self, pair_address):
        require(pair_address % 4 == 0, 'Owned index array must be aligned')
        require(0x80200000 <= pair_address <= 0x807FFFFF - 23,
                'Owned index array must be reserved in independent expanded RAM')
        self.pair_address = pair_address
        self.generation = 0
        self.context = None
        self.pairs = None
        self.disabled = False

    def invalidate(self):
        self.context = None
        self.pairs = None

    def fetch(self, pc, context):
        """Observer preserves original opcode fetch and increment externally."""
        if pc == END:
            self.invalidate()
            return
        if pc != START:
            return
        self.invalidate()
        if self.disabled or not context.valid():
            return
        if self.generation == 0xFFFFFFFF:
            self.disabled = True
            return
        self.generation += 1
        self.context = context

    def root_reset(self):
        # Future integration must invalidate on the existing root lifecycle,
        # even if a new root subsequently has identical pointer and prefix.
        self.invalidate()

    def fill(self, receipt):
        good = (not self.disabled and self.context is not None and
                receipt.context == self.context and receipt.context.valid() and
                receipt.identity.valid() and receipt.generation == self.generation and
                receipt.result == 0 and receipt.index == 189 and
                receipt.old_pointer == 0xFFFFFFFF and receipt.shift == 3 and
                receipt.format == 3 and receipt.destination == STAGING and
                receipt.pairs == PAIRS)
        if not good:
            self.invalidate()
            return False
        # Immutable values verified against independently authenticated header.
        self.pairs = tuple(tuple(pair) for pair in receipt.pairs)
        return True

    def lookup(self, context, identity, mode, index, old_pointer):
        """Return original pointer on miss; caller retains native payload I/O."""
        if (self.disabled or self.context is None or self.pairs is None or
                context != self.context or not context.valid() or
                not identity.valid()):
            self.invalidate()
            return old_pointer
        if mode != FILE_ID or index not in PAIR_INDICES or old_pointer != 0xFFFFFFFF:
            return old_pointer
        # Native loader accesses returned_base + index*8. No global table edit.
        return self.pair_address - HEADER_PAIR_OFFSET
