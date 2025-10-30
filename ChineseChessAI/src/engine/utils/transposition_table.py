from dataclasses import dataclass
from typing import Optional

TT_EXACT = 0
TT_LOWER = 1
TT_UPPER = 2

@dataclass
class TTEntry:
    key: int
    depth: int
    flag: int
    value: int
    move: Optional[tuple]

class TranspositionTable:
    def __init__(self, max_entries: int = 1_000_003):
        # use dict + depth-preferred replacement
        self.table = {}
        self.max_entries = max_entries

    def probe(self, key: int) -> Optional[TTEntry]:
        return self.table.get(key)

    def store(self, key: int, depth: int, flag: int, value: int, move=None):
        e = self.table.get(key)
        if e is None or depth >= e.depth:
            self.table[key] = TTEntry(key, depth, flag, value, move)
            # simple size control: drop arbitrary items if too large
            if len(self.table) > self.max_entries:
                # pop first (not ideal, but fine for demo)
                self.table.pop(next(iter(self.table)))
