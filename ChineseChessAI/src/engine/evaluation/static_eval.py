from src.common.constants import *

class StaticEvaluator:
    def __init__(self):
        pass

    def evaluate(self, board) -> int:
        mat = 0
        for idx, pc in enumerate(board.pieces):
            if pc == EMPTY:
                continue
            color = 1 if pc > 0 else -1
            ptype = abs(pc)
            mat += color * MATERIAL.get(ptype, 0)
        return mat * board.side_to_move
