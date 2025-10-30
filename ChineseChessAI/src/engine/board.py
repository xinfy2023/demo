from typing import List, Tuple, Optional
from src.common.constants import *

Move = Tuple[int, int, int, int]  # (from_c, from_r, to_c, to_r)

class Board:
    """Board holds a 9x10 grid. Positive pieces are RED, negative are BLACK.
    Coordinate: col x in [0..8] left->right, row y in [0..9] top->bottom. Red starts at top (y=0..3).
    """
    def __init__(self):
        self.pieces: List[int] = [EMPTY] * (BOARD_COLS * BOARD_ROWS)
        self.side_to_move: int = RED
        self.history: List[Tuple[Move, int, int]] = []  # (move, captured, prev_hash)
        # zobrist
        self._init_zobrist()
        self.reset_start_position()

    # Setup
    def reset_start_position(self):
        self.pieces = [EMPTY] * (BOARD_COLS * BOARD_ROWS)
        self.side_to_move = RED
        # Red back rank (top)
        self._set(0,0, RED*R); self._set(1,0, RED*N); self._set(2,0, RED*E); self._set(3,0, RED*A)
        self._set(4,0, RED*K); self._set(5,0, RED*A); self._set(6,0, RED*E); self._set(7,0, RED*N); self._set(8,0, RED*R)
        # Red cannons and pawns
        self._set(1,2, RED*C); self._set(7,2, RED*C)
        for x in [0,2,4,6,8]: self._set(x,3, RED*P)
        # Black back rank (bottom)
        self._set(0,9, BLACK*R); self._set(1,9, BLACK*N); self._set(2,9, BLACK*E); self._set(3,9, BLACK*A)
        self._set(4,9, BLACK*K); self._set(5,9, BLACK*A); self._set(6,9, BLACK*E); self._set(7,9, BLACK*N); self._set(8,9, BLACK*R)
        # Black cannons and pawns
        self._set(1,7, BLACK*C); self._set(7,7, BLACK*C)
        for x in [0,2,4,6,8]: self._set(x,6, BLACK*P)
        self.history.clear()
        self.hash = self._compute_hash_full()

    # Access
    def _idx(self, c: int, r: int) -> int:
        return to_index(c, r)

    def _get(self, c: int, r: int) -> int:
        return self.pieces[self._idx(c, r)]

    def _set(self, c: int, r: int, pc: int):
        self.pieces[self._idx(c, r)] = pc

    # Zobrist hashing
    def _init_zobrist(self):
        import random
        random.seed(20251029)
        self.z_keys = [[[0 for _ in range(BOARD_COLS*BOARD_ROWS)] for _ in range(7)] for _ in range(2)]
        for color in range(2):
            for p in range(7):
                for sq in range(BOARD_COLS*BOARD_ROWS):
                    self.z_keys[color][p][sq] = random.getrandbits(64)
        self.z_side = random.getrandbits(64)
        self.hash = 0

    def _compute_hash_full(self) -> int:
        h = 0
        for sq, pc in enumerate(self.pieces):
            if pc == EMPTY:
                continue
            color = 0 if pc > 0 else 1
            pidx = abs(pc) - 1
            h ^= self.z_keys[color][pidx][sq]
        if self.side_to_move == RED:
            h ^= self.z_side
        return h

    # Moves
    def generate_legal_moves(self) -> List[Move]:
        moves = self._generate_pseudo_moves()
        legal: List[Move] = []
        stm = self.side_to_move
        for mv in moves:
            captured = self._do(mv)
            in_check = self.is_in_check(stm)
            self._undo(mv, captured)
            if not in_check:
                legal.append(mv)
        return legal

    def generate_capture_moves(self) -> List[Move]:
        """Generate legal capture moves only (uses self-check filtering)."""
        cand: List[Move] = []
        stm = self.side_to_move
        for r in range(BOARD_ROWS):
            for c in range(BOARD_COLS):
                pc = self._get(c, r)
                if pc == EMPTY or (1 if pc > 0 else -1) != stm:
                    continue
                ptype = abs(pc)
                if ptype == R:
                    cand += [mv for mv in self._rook_moves(c, r) if self._get(mv[2], mv[3]) != EMPTY]
                elif ptype == N:
                    cand += [mv for mv in self._knight_moves(c, r) if self._get(mv[2], mv[3]) != EMPTY]
                elif ptype == C:
                    cand += [mv for mv in self._cannon_moves(c, r) if self._get(mv[2], mv[3]) != EMPTY]
                elif ptype == P:
                    cand += [mv for mv in self._pawn_moves(c, r) if self._get(mv[2], mv[3]) != EMPTY]
                elif ptype == K:
                    cand += [mv for mv in self._king_moves(c, r) if self._get(mv[2], mv[3]) != EMPTY]
                elif ptype == A:
                    cand += [mv for mv in self._advisor_moves(c, r) if self._get(mv[2], mv[3]) != EMPTY]
                elif ptype == E:
                    cand += [mv for mv in self._elephant_moves(c, r) if self._get(mv[2], mv[3]) != EMPTY]
        legal: List[Move] = []
        for mv in cand:
            captured = self._do(mv)
            if not self.is_in_check(-self.side_to_move):
                legal.append(mv)
            self._undo(mv, captured)
        return legal

    def _generate_pseudo_moves(self) -> List[Move]:
        moves: List[Move] = []
        for r in range(BOARD_ROWS):
            for c in range(BOARD_COLS):
                pc = self._get(c, r)
                if pc == EMPTY or (1 if pc > 0 else -1) != self.side_to_move:
                    continue
                ptype = abs(pc)
                if ptype == R:
                    moves += self._rook_moves(c, r)
                elif ptype == N:
                    moves += self._knight_moves(c, r)
                elif ptype == C:
                    moves += self._cannon_moves(c, r)
                elif ptype == P:
                    moves += self._pawn_moves(c, r)
                elif ptype == K:
                    moves += self._king_moves(c, r)
                elif ptype == A:
                    moves += self._advisor_moves(c, r)
                elif ptype == E:
                    moves += self._elephant_moves(c, r)
        return moves

    def make_move(self, mv: Move):
        self._do(mv)

    def _do(self, mv: Move) -> int:
        fc, fr, tc, tr = mv
        src = self._idx(fc, fr)
        dst = self._idx(tc, tr)
        moving = self.pieces[src]
        captured = self.pieces[dst]
        prev_hash = self.hash
        # update hash incrementally
        color = 0 if moving > 0 else 1
        pidx = abs(moving) - 1
        self.hash ^= self.z_keys[color][pidx][src]
        if captured != EMPTY:
            ccolor = 0 if captured > 0 else 1
            cpidx = abs(captured) - 1
            self.hash ^= self.z_keys[ccolor][cpidx][dst]
        self.hash ^= self.z_keys[color][pidx][dst]
        self.hash ^= self.z_side
        # apply board
        self.pieces[dst] = moving
        self.pieces[src] = EMPTY
        self.history.append((mv, captured, prev_hash))
        self.side_to_move = -self.side_to_move
        return captured

    def unmake_move(self):
        mv, captured, prev_hash = self.history.pop()
        fc, fr, tc, tr = mv
        src = self._idx(fc, fr)
        dst = self._idx(tc, tr)
        moving = self.pieces[dst]
        self.pieces[src] = moving
        self.pieces[dst] = captured
        self.side_to_move = -self.side_to_move
        self.hash = prev_hash

    def _undo(self, mv: Move, captured: int):
        self.unmake_move()

    # Check detection
    def is_in_check(self, color: int) -> bool:
        kc, kr = self._find_king(color)
        if kc is None:
            return True
        return self._is_square_attacked(kc, kr, -color)

    def _find_king(self, color: int) -> Tuple[Optional[int], Optional[int]]:
        target = color * K
        for r in range(BOARD_ROWS):
            for c in range(BOARD_COLS):
                if self._get(c, r) == target:
                    return c, r
        return None, None

    def _is_square_attacked(self, c: int, r: int, by_color: int) -> bool:
        # 1) Horizontal rays
        # Left
        cc = c - 1
        blockers = 0
        while cc >= 0:
            pc = self._get(cc, r)
            if pc != EMPTY:
                if (1 if pc > 0 else -1) == by_color:
                    if abs(pc) == R and blockers == 0:
                        return True
                    if abs(pc) == C and blockers == 1:
                        return True
                blockers += 1
                break
            cc -= 1
        cc2 = cc - 1
        while cc2 >= 0 and blockers == 1:
            pc2 = self._get(cc2, r)
            if pc2 != EMPTY:
                if (1 if pc2 > 0 else -1) == by_color and abs(pc2) == C:
                    return True
                break
            cc2 -= 1
        # Right
        cc = c + 1
        blockers = 0
        while cc < BOARD_COLS:
            pc = self._get(cc, r)
            if pc != EMPTY:
                if (1 if pc > 0 else -1) == by_color:
                    if abs(pc) == R and blockers == 0:
                        return True
                    if abs(pc) == C and blockers == 1:
                        return True
                blockers += 1
                break
            cc += 1
        cc2 = cc + 1
        while cc2 < BOARD_COLS and blockers == 1:
            pc2 = self._get(cc2, r)
            if pc2 != EMPTY:
                if (1 if pc2 > 0 else -1) == by_color and abs(pc2) == C:
                    return True
                break
            cc2 += 1
        # 2) Vertical rays (include flying general)
        rr = r - 1
        blockers = 0
        while rr >= 0:
            pc = self._get(c, rr)
            if pc != EMPTY:
                if (1 if pc > 0 else -1) == by_color:
                    if abs(pc) == R and blockers == 0:
                        return True
                    if abs(pc) == C and blockers == 1:
                        return True
                    if abs(pc) == K and blockers == 0:
                        return True
                blockers += 1
                break
            rr -= 1
        rr2 = rr - 1
        while rr2 >= 0 and blockers == 1:
            pc2 = self._get(c, rr2)
            if pc2 != EMPTY:
                if (1 if pc2 > 0 else -1) == by_color and abs(pc2) == C:
                    return True
                break
            rr2 -= 1
        rr = r + 1
        blockers = 0
        while rr < BOARD_ROWS:
            pc = self._get(c, rr)
            if pc != EMPTY:
                if (1 if pc > 0 else -1) == by_color:
                    if abs(pc) == R and blockers == 0:
                        return True
                    if abs(pc) == C and blockers == 1:
                        return True
                    if abs(pc) == K and blockers == 0:
                        return True
                blockers += 1
                break
            rr += 1
        rr2 = rr + 1
        while rr2 < BOARD_ROWS and blockers == 1:
            pc2 = self._get(c, rr2)
            if pc2 != EMPTY:
                if (1 if pc2 > 0 else -1) == by_color and abs(pc2) == C:
                    return True
                break
            rr2 += 1

        # 3) Knights
        for (lc, lr, tc2, tr2) in [
            (1,0, 2,1), (1,0, 2,-1), (-1,0,-2,1), (-1,0,-2,-1),
            (0,1, 1,2), (0,1, -1,2), (0,-1, 1,-2), (0,-1, -1,-2)
        ]:
            bc, br = c - tc2 + lc, r - tr2 + lr  # reverse
            oc, orr = c - tc2, r - tr2
            if not in_bounds(oc, orr) or not in_bounds(bc, br):
                continue
            if self._get(bc, br) != EMPTY:
                continue
            pc = self._get(oc, orr)
            if pc != EMPTY and (1 if pc > 0 else -1) == by_color and abs(pc) == N:
                return True

        # 4) Advisors (within palace)
        palace_cols_red = range(3,6)
        palace_rows_red = range(0,3)
        palace_cols_black = range(3,6)
        palace_rows_black = range(7,10)
        for dc, dr in [(1,1),(1,-1),(-1,1),(-1,-1)]:
            oc, orr = c - dc, r - dr
            if not in_bounds(oc, orr):
                continue
            pc = self._get(oc, orr)
            if pc != EMPTY and (1 if pc > 0 else -1) == by_color and abs(pc) == A:
                if pc > 0:
                    if oc in palace_cols_red and orr in palace_rows_red:
                        return True
                else:
                    if oc in palace_cols_black and orr in palace_rows_black:
                        return True

        # 5) Elephants (2-step diag, eye empty, cannot cross river)
        for dc, dr in [(2,2),(2,-2),(-2,2),(-2,-2)]:
            oc, orr = c - dc, r - dr
            bc, br = c - dc//2, r - dr//2
            if not in_bounds(oc, orr) or not in_bounds(bc, br):
                continue
            if self._get(bc, br) != EMPTY:
                continue
            pc = self._get(oc, orr)
            if pc != EMPTY and (1 if pc > 0 else -1) == by_color and abs(pc) == E:
                if pc > 0 and orr <= 4 and r <= 4:
                    return True
                if pc < 0 and orr >= 5 and r >= 5:
                    return True

        # 6) Pawns
        if by_color == RED:
            oc, orr = c, r - 1
            if in_bounds(oc, orr) and self._get(oc, orr) == RED*P:
                return True
            for dc in (-1, 1):
                oc, orr = c - dc, r
                if in_bounds(oc, orr) and self._get(oc, orr) == RED*P and orr >= 5:
                    return True
        else:
            oc, orr = c, r + 1
            if in_bounds(oc, orr) and self._get(oc, orr) == BLACK*P:
                return True
            for dc in (-1, 1):
                oc, orr = c - dc, r
                if in_bounds(oc, orr) and self._get(oc, orr) == BLACK*P and orr <= 4:
                    return True

        return False

    # Piece move generators
    def _rook_moves(self, c, r):
        ms = []
        color = 1 if self._get(c, r) > 0 else -1
        for dc, dr in [(1,0),(-1,0),(0,1),(0,-1)]:
            cc, rr = c+dc, r+dr
            while in_bounds(cc, rr):
                pc = self._get(cc, rr)
                if pc == EMPTY:
                    ms.append((c,r,cc,rr))
                    cc += dc; rr += dr
                else:
                    if (1 if pc > 0 else -1) != color:
                        ms.append((c,r,cc,rr))
                    break
        return ms

    def _cannon_moves(self, c, r):
        ms = []
        color = 1 if self._get(c, r) > 0 else -1
        for dc, dr in [(1,0),(-1,0),(0,1),(0,-1)]:
            cc, rr = c+dc, r+dr
            # quiet moves until first blocker
            while in_bounds(cc, rr):
                pc = self._get(cc, rr)
                if pc == EMPTY:
                    ms.append((c,r,cc,rr))
                    cc += dc; rr += dr
                else:
                    # jump over screen, then first enemy can be captured
                    cc2, rr2 = cc+dc, rr+dr
                    while in_bounds(cc2, rr2):
                        pc2 = self._get(cc2, rr2)
                        if pc2 != EMPTY:
                            if (1 if pc2 > 0 else -1) != color:
                                ms.append((c,r,cc2,rr2))
                            break
                        cc2 += dc; rr2 += dr
                    break
        return ms

    def _knight_moves(self, c, r):
        ms = []
        color = 1 if self._get(c, r) > 0 else -1
        for (lc, lr, tc2, tr2) in [
            (1,0, 2,1), (1,0, 2,-1), (-1,0,-2,1), (-1,0,-2,-1),
            (0,1, 1,2), (0,1, -1,2), (0,-1, 1,-2), (0,-1, -1,-2)
        ]:
            bc, br = c+lc, r+lr
            if not in_bounds(bc, br) or self._get(bc, br) != EMPTY:
                continue
            cc, rr = c+tc2, r+tr2
            if not in_bounds(cc, rr):
                continue
            pc = self._get(cc, rr)
            if pc == EMPTY or (1 if pc > 0 else -1) != color:
                ms.append((c,r,cc,rr))
        return ms

    def _pawn_moves(self, c, r):
        ms = []
        color = 1 if self._get(c, r) > 0 else -1
        forward = 1 if color == RED else -1
        cc, rr = c, r+forward
        if in_bounds(cc, rr):
            pc = self._get(cc, rr)
            if pc == EMPTY or (1 if pc > 0 else -1) != color:
                ms.append((c,r,cc,rr))
        crossed = (r >= 5) if color == RED else (r <= 4)
        if crossed:
            for dc in (-1,1):
                cc, rr = c+dc, r
                if in_bounds(cc, rr):
                    pc = self._get(cc, rr)
                    if pc == EMPTY or (1 if pc > 0 else -1) != color:
                        ms.append((c,r,cc,rr))
        return ms

    def _king_moves(self, c, r):
        ms = []
        color = 1 if self._get(c, r) > 0 else -1
        palace_cols = range(3,6)
        palace_rows = range(0,3) if color == RED else range(7,10)
        for dc, dr in [(1,0),(-1,0),(0,1),(0,-1)]:
            cc, rr = c+dc, r+dr
            if cc in palace_cols and rr in palace_rows:
                pc = self._get(cc, rr)
                if pc == EMPTY or (1 if pc > 0 else -1) != color:
                    ms.append((c,r,cc,rr))
        # flying general capture
        cc, rr = c, r + (1 if color == RED else -1)
        while in_bounds(cc, rr):
            pc = self._get(cc, rr)
            if pc != EMPTY:
                if abs(pc) == K and (1 if pc > 0 else -1) != color:
                    ms.append((c,r,cc,rr))
                break
            rr += (1 if color == RED else -1)
        return ms

    def _advisor_moves(self, c, r):
        ms = []
        color = 1 if self._get(c, r) > 0 else -1
        palace_cols = range(3,6)
        palace_rows = range(0,3) if color == RED else range(7,10)
        for dc, dr in [(1,1),(1,-1),(-1,1),(-1,-1)]:
            cc, rr = c+dc, r+dr
            if cc in palace_cols and rr in palace_rows:
                pc = self._get(cc, rr)
                if pc == EMPTY or (1 if pc > 0 else -1) != color:
                    ms.append((c,r,cc,rr))
        return ms

    def _elephant_moves(self, c, r):
        ms = []
        color = 1 if self._get(c, r) > 0 else -1
        for dc, dr in [(2,2),(2,-2),(-2,2),(-2,-2)]:
            cc, rr = c+dc, r+dr
            bc, br = c+dc//2, r+dr//2
            if not in_bounds(cc, rr) or self._get(bc, br) != EMPTY:
                continue
            if color == RED and rr > 4:
                continue
            if color == BLACK and rr < 5:
                continue
            pc = self._get(cc, rr)
            if pc == EMPTY or (1 if pc > 0 else -1) != color:
                ms.append((c,r,cc,rr))
        return ms

    # Move formatting
    @staticmethod
    def move_to_ucci(mv: Move) -> str:
        fc, fr, tc, tr = mv
        return cr_to_ucci(fc, fr) + cr_to_ucci(tc, tr)

    @staticmethod
    def ucci_to_move(s: str) -> Move:
        fc, fr = ucci_to_cr(s[:2])
        tc, tr = ucci_to_cr(s[2:])
        return (fc, fr, tc, tr)
