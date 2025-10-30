from typing import List, Tuple
from src.common.constants import *

# Helper: material values for MVV-LVA/SEE
VAL = MATERIAL

def see(board, mv: Tuple[int,int,int,int]) -> int:
    """Static Exchange Evaluation for Chinese chess with cannon awareness.
    Returns net material gain (>=0 means non-losing capture) from side-to-move perspective.
    """
    fc, fr, tc, tr = mv
    src = to_index(fc, fr)
    dst = to_index(tc, tr)
    occ = list(board.pieces)  # local occupancy
    side = board.side_to_move
    moving = occ[src]
    target = occ[dst]
    if target == EMPTY:
        return 0

    gains: List[int] = []
    gains.append(VAL.get(abs(target), 0))

    # apply first capture by the given move
    occ[dst] = moving
    occ[src] = EMPTY
    side = -side

    last_gain = gains[0]
    while True:
        attacker_sq, attacker_pc = _least_valuable_attacker(occ, tc, tr, side)
        if attacker_sq is None:
            break
        gains.append(VAL.get(abs(attacker_pc), 0) - last_gain)
        # move attacker to target square
        occ[attacker_sq] = EMPTY
        occ[dst] = attacker_pc
        side = -side
        last_gain = gains[-1]

    # backpropagate optimal play (correct sign form)
    for i in range(len(gains) - 1, 0, -1):
        gains[i-1] = -max(-gains[i-1], gains[i])
    return gains[0]


def _least_valuable_attacker(occ: List[int], tc: int, tr: int, side: int):
    best_sq = None
    best_pc = None
    best_val = 10**9
    for r in range(BOARD_ROWS):
        for c in range(BOARD_COLS):
            pc = occ[to_index(c, r)]
            if pc == EMPTY or (1 if pc > 0 else -1) != side:
                continue
            if _attacks_square(occ, c, r, tc, tr):
                v = VAL.get(abs(pc), 0)
                if v < best_val:
                    best_val = v
                    best_sq = to_index(c, r)
                    best_pc = pc
    return best_sq, best_pc


def _clear_between(occ: List[int], c1: int, r1: int, c2: int, r2: int) -> int:
    """Return number of blockers between (exclusive)."""
    if not (c1 == c2 or r1 == r2):
        return 999  # not aligned
    dc = 0 if c2 == c1 else (1 if c2 > c1 else -1)
    dr = 0 if r2 == r1 else (1 if r2 > r1 else -1)
    cc, rr = c1 + dc, r1 + dr
    cnt = 0
    while (cc != c2) or (rr != r2):
        if occ[to_index(cc, rr)] != EMPTY:
            cnt += 1
        cc += dc
        rr += dr
    return cnt


def _attacks_square(occ: List[int], ac: int, ar: int, tc: int, tr: int) -> bool:
    pc = occ[to_index(ac, ar)]
    if pc == EMPTY:
        return False
    color = RED if pc > 0 else BLACK
    p = abs(pc)
    if ac == tc and ar == tr:
        return False
    if p == R:
        if ac == tc or ar == tr:
            return _clear_between(occ, ac, ar, tc, tr) == 0
        return False
    if p == C:
        if ac == tc or ar == tr:
            return _clear_between(occ, ac, ar, tc, tr) == 1
        return False
    if p == N:
        for (lc, lr, tc2, tr2) in [
            (1,0, 2,1), (1,0, 2,-1), (-1,0,-2,1), (-1,0,-2,-1),
            (0,1, 1,2), (0,1, -1,2), (0,-1, 1,-2), (0,-1, -1,-2)
        ]:
            bc, br = ac+lc, ar+lr
            if not in_bounds(bc, br) or occ[to_index(bc, br)] != EMPTY:
                continue
            cc, rr = ac+tc2, ar+tr2
            if cc == tc and rr == tr:
                return True
        return False
    if p == P:
        forward = 1 if color == RED else -1
        if ac == tc and ar + forward == tr:
            return True
        crossed = (ar >= 5) if color == RED else (ar <= 4)
        if crossed and ar == tr and abs(ac - tc) == 1:
            return True
        return False
    if p == K:
        palace_cols = range(3,6)
        palace_rows = range(0,3) if color == RED else range(7,10)
        if tc in palace_cols and tr in palace_rows and abs(ac - tc) + abs(ar - tr) == 1:
            return True
        return False
    if p == A:
        palace_cols = range(3,6)
        palace_rows = range(0,3) if color == RED else range(7,10)
        if ac in palace_cols and ar in palace_rows and tc in palace_cols and tr in palace_rows:
            if abs(ac - tc) == 1 and abs(ar - tr) == 1:
                return True
        return False
    if p == E:
        if abs(ac - tc) == 2 and abs(ar - tr) == 2:
            bc, br = (ac + tc)//2, (ar + tr)//2
            if occ[to_index(bc, br)] != EMPTY:
                return False
            if (pc > 0 and tr > 4) or (pc < 0 and tr < 5):
                return False
            return True
        return False
    return False


def mvv_lva(board, mv: Tuple[int,int,int,int]) -> int:
    fc, fr, tc, tr = mv
    victim = abs(board._get(tc, tr))
    attacker = abs(board._get(fc, fr))
    return VAL.get(victim, 0) * 100 - VAL.get(attacker, 0)
