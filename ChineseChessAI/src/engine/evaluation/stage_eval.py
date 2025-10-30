from src.common.constants import *
from typing import Tuple

class StageEvaluator:
    def __init__(self, weights: dict | None = None):
        # Base weights (can be tuned)
        self.W_ADVISOR_OPEN = 40
        self.W_ADVISOR_END = 20
        self.W_ELEPHANT_OPEN = 40
        self.W_ELEPHANT_END = 20
        self.W_KING_RING_OPEN = 25
        self.W_KING_RING_END = 10
        self.W_PAWN_CROSS_OPEN = 30
        self.W_PAWN_CROSS_END = 60
        self.W_PAWN_ADV_OPEN = 5
        self.W_PAWN_ADV_END = 10
        # New features
        self.W_MOBILITY_OPEN = 1     # per move
        self.W_MOBILITY_END = 1
        self.W_BLOCKED_KNIGHT = 3    # per blocked leg
        self.W_BLOCKED_ELEPHANT = 2  # per blocked eye
        if weights:
            self.set_weights(weights)

    # Weight helpers
    def get_weights(self) -> dict:
        return {
            'W_ADVISOR_OPEN': self.W_ADVISOR_OPEN,
            'W_ADVISOR_END': self.W_ADVISOR_END,
            'W_ELEPHANT_OPEN': self.W_ELEPHANT_OPEN,
            'W_ELEPHANT_END': self.W_ELEPHANT_END,
            'W_KING_RING_OPEN': self.W_KING_RING_OPEN,
            'W_KING_RING_END': self.W_KING_RING_END,
            'W_PAWN_CROSS_OPEN': self.W_PAWN_CROSS_OPEN,
            'W_PAWN_CROSS_END': self.W_PAWN_CROSS_END,
            'W_PAWN_ADV_OPEN': self.W_PAWN_ADV_OPEN,
            'W_PAWN_ADV_END': self.W_PAWN_ADV_END,
            'W_MOBILITY_OPEN': self.W_MOBILITY_OPEN,
            'W_MOBILITY_END': self.W_MOBILITY_END,
            'W_BLOCKED_KNIGHT': self.W_BLOCKED_KNIGHT,
            'W_BLOCKED_ELEPHANT': self.W_BLOCKED_ELEPHANT,
        }

    def set_weights(self, w: dict):
        for k, v in w.items():
            if hasattr(self, k):
                setattr(self, k, v)

    # Main eval
    def evaluate(self, board) -> int:
        phase = self._compute_phase(board)  # 0..1, 0=open, 1=end
        mat = 0
        red_counts = {A:0, E:0, P:0}
        black_counts = {A:0, E:0, P:0}
        red_pawn_adv = 0
        black_pawn_adv = 0
        # mobility and blocked
        red_mob = 0
        black_mob = 0
        red_blk_kn = 0
        black_blk_kn = 0
        red_blk_el = 0
        black_blk_el = 0
        for idx, pc in enumerate(board.pieces):
            if pc == EMPTY:
                continue
            color = RED if pc > 0 else BLACK
            p = abs(pc)
            mat += (1 if color == RED else -1) * MATERIAL.get(p, 0)
            c, r = idx % BOARD_COLS, idx // BOARD_COLS
            if p in (A, E, P):
                if color == RED:
                    red_counts[p] += 1
                else:
                    black_counts[p] += 1
            if p == P:
                if color == RED:
                    if r >= 5:
                        red_pawn_adv += (r - 4)
                else:
                    if r <= 4:
                        black_pawn_adv += (5 - r)
            # mobility counts (pseudo-legal)
            if p == R:
                m = len(board._rook_moves(c, r))
                if color == RED: red_mob += m
                else: black_mob += m
            elif p == N:
                m = len(board._knight_moves(c, r))
                if color == RED: red_mob += m
                else: black_mob += m
                # blocked legs
                blegs = self._knight_blocked_legs(board, c, r)
                if color == RED: red_blk_kn += blegs
                else: black_blk_kn += blegs
            elif p == C:
                m = len(board._cannon_moves(c, r))
                if color == RED: red_mob += m
                else: black_mob += m
            elif p == E:
                # blocked eyes for elephants (consider only own-side legal directions)
                beyes = self._elephant_blocked_eyes(board, c, r, color)
                if color == RED: red_blk_el += beyes
                else: black_blk_el += beyes

        # king safety ring
        red_ks, black_ks = self._king_safety(board)
        # Blend weights
        w_adv = self._blend(self.W_ADVISOR_OPEN, self.W_ADVISOR_END, phase)
        w_ele = self._blend(self.W_ELEPHANT_OPEN, self.W_ELEPHANT_END, phase)
        w_ring = self._blend(self.W_KING_RING_OPEN, self.W_KING_RING_END, phase)
        w_pawn_cross = self._blend(self.W_PAWN_CROSS_OPEN, self.W_PAWN_CROSS_END, phase)
        w_pawn_adv = self._blend(self.W_PAWN_ADV_OPEN, self.W_PAWN_ADV_END, phase)
        w_mob = self._blend(self.W_MOBILITY_OPEN, self.W_MOBILITY_END, phase)
        # scores
        red_score = 0
        black_score = 0
        red_score += w_adv * red_counts[A] + w_ele * red_counts[E]
        black_score += w_adv * black_counts[A] + w_ele * black_counts[E]
        red_score -= w_ring * red_ks
        black_score -= w_ring * black_ks
        red_cross = self._count_crossed_pawns(board, RED)
        black_cross = self._count_crossed_pawns(board, BLACK)
        red_score += w_pawn_cross * red_cross + w_pawn_adv * red_pawn_adv
        black_score += w_pawn_cross * black_cross + w_pawn_adv * black_pawn_adv
        # mobility
        red_score += w_mob * red_mob
        black_score += w_mob * black_mob
        # blocked penalties
        red_score -= self.W_BLOCKED_KNIGHT * red_blk_kn
        black_score -= self.W_BLOCKED_KNIGHT * black_blk_kn
        red_score -= self.W_BLOCKED_ELEPHANT * red_blk_el
        black_score -= self.W_BLOCKED_ELEPHANT * black_blk_el

        total = (mat + (red_score - black_score))
        return total * board.side_to_move

    # Helpers
    def _blend(self, open_w, end_w, phase: float) -> float:
        return open_w * (1.0 - phase) + end_w * phase

    def _compute_phase(self, board) -> float:
        start_counts = {R:2, N:2, C:2, E:2, A:2}
        total = sum(start_counts.values()) * 2
        remain_map = {R:0, N:0, C:0, E:0, A:0}
        for pc in board.pieces:
            if pc == EMPTY: continue
            p = abs(pc)
            if p in remain_map:
                remain_map[p] += 1
        remaining = sum(remain_map.values())
        phase = 1.0 - (remaining / total) if total > 0 else 0.0
        if phase < 0: phase = 0.0
        if phase > 1: phase = 1.0
        return phase

    def _count_crossed_pawns(self, board, color: int) -> int:
        cnt = 0
        for r in range(BOARD_ROWS):
            for c in range(BOARD_COLS):
                pc = board._get(c, r)
                if pc == color * P:
                    if (color == RED and r >= 5) or (color == BLACK and r <= 4):
                        cnt += 1
        return cnt

    def _king_safety(self, board) -> Tuple[int,int]:
        def ring_attacked(color: int) -> int:
            kc, kr = board._find_king(color)
            if kc is None: return 8
            palace_cols = range(3,6)
            palace_rows = range(0,3) if color == RED else range(7,10)
            cnt = 0
            for dc, dr in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
                cc, rr = kc+dc, kr+dr
                if cc in palace_cols and rr in palace_rows:
                    if board._is_square_attacked(cc, rr, -color):
                        cnt += 1
            return cnt
        return ring_attacked(RED), ring_attacked(BLACK)

    def _knight_blocked_legs(self, board, c: int, r: int) -> int:
        cnt = 0
        for (lc, lr) in [(1,0),(-1,0),(0,1),(0,-1)]:
            bc, br = c+lc, r+lr
            if in_bounds(bc, br) and board._get(bc, br) != EMPTY:
                cnt += 1
        return cnt

    def _elephant_blocked_eyes(self, board, c: int, r: int, color: int) -> int:
        cnt = 0
        for dc, dr in [(2,2),(2,-2),(-2,2),(-2,-2)]:
            cc, rr = c+dc, r+dr
            bc, br = c+dc//2, r+dr//2
            if not in_bounds(cc, rr):
                continue
            # elephants cannot cross river, ignore directions that are illegal by rule
            if color == RED and rr > 4: continue
            if color == BLACK and rr < 5: continue
            if board._get(bc, br) != EMPTY:
                cnt += 1
        return cnt
