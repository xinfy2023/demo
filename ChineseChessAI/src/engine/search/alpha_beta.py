from config import search_config
from typing import Optional, Tuple, List
from src.engine.evaluation.static_eval import StaticEvaluator
from src.engine.evaluation.stage_eval import StageEvaluator
from src.engine.utils.transposition_table import TranspositionTable, TT_EXACT, TT_LOWER, TT_UPPER
from src.engine.utils.performance_counter import PerformanceCounter
from src.common.constants import EMPTY
from src.engine.evaluation.see import see, mvv_lva

INF = 10**9

class AlphaBetaSearch:
    def __init__(self, depth=4, use_tt=True, move_orderer=None, evaluator=None):
        self.depth = depth
        self.use_tt = use_tt
        self.move_orderer = move_orderer
        self.eval = (evaluator if evaluator is not None else StageEvaluator())
        self.tt = TranspositionTable() if use_tt else None
        self.perf = PerformanceCounter()
        self.max_ply = 128
        self.killers = [[None, None] for _ in range(self.max_ply)]
        self.history = {}
        self.policy = None

    def search(self, board) -> Optional[Tuple[int,int,int,int]]:
        self.perf.reset(); self.perf.start()
        best_mv = None
        best_score = -INF
        alpha_root = -INF
        beta_root = INF
        for d in range(1, self.depth+1):
            if getattr(search_config, 'USE_KILLER_MOVES', True):
                self.killers = [[None, None] for _ in range(self.max_ply)]
            if getattr(search_config, 'USE_HISTORY', True):
                self.history.clear()
            score, mv = self._search_depth(board, d, alpha_root, beta_root)
            if mv is not None:
                best_mv, best_score = mv, score
            alpha_root, beta_root = score - 200, score + 200
        self.perf.end()
        return best_mv

    def _search_depth(self, board, depth, alpha, beta):
        best_mv = None
        best_score = -INF
        moves = board.generate_legal_moves()
        if not moves:
            return self.eval.evaluate(board), None
        moves = self._order_moves(board, moves, ply=0)
        for idx, mv in enumerate(moves):
            captured = board._do(mv)
            score = - self._alphabeta(board, depth-1, -beta, -alpha, ply=1, move_index=idx)
            board._undo(mv, captured)
            if score > best_score:
                best_score = score
                best_mv = mv
            if best_score > alpha:
                alpha = best_score
            if alpha >= beta:
                break
        if self.tt is not None and best_mv is not None:
            self.tt.store(board.hash, depth, TT_EXACT, best_score, move=best_mv)
        return best_score, best_mv

    def _alphabeta(self, board, depth, alpha, beta, ply: int, move_index: int=0):
        self.perf.nodes += 1
        alpha_orig = alpha
        if depth <= 0:
            return self._quiescence(board, alpha, beta)
        if self.tt is not None:
            self.perf.tt_probes += 1
            e = self.tt.probe(board.hash)
            if e is not None and e.depth >= depth:
                self.perf.tt_hits += 1
                if e.flag == TT_EXACT:
                    self.perf.tt_cutoffs += 1
                    return e.value
                elif e.flag == TT_LOWER and e.value > alpha:
                    alpha = max(alpha, e.value)
                    if alpha >= beta:
                        self.perf.tt_cutoffs += 1
                        return e.value
                elif e.flag == TT_UPPER and e.value < beta:
                    beta = min(beta, e.value)
                    if alpha >= beta:
                        self.perf.tt_cutoffs += 1
                        return e.value
        best = -INF
        best_mv = None
        moves = board.generate_legal_moves()
        if not moves:
            return self.eval.evaluate(board)
        tt_move = None
        if self.tt is not None:
            te = self.tt.probe(board.hash)
            if te is not None:
                tt_move = te.move
        moves = self._order_moves(board, moves, tt_move=tt_move, ply=ply)
        for idx, mv in enumerate(moves):
            is_capture = (board._get(mv[2], mv[3]) != EMPTY)
            side_before = board.side_to_move
            captured = board._do(mv)
            gives_check = board.is_in_check(board.side_to_move)
            do_lmr = (getattr(search_config, 'USE_LMR', True) and depth >= 3 and (not is_capture) and (not gives_check) and idx >= 3 and (tt_move is None or mv != tt_move))
            if do_lmr:
                r = 1
                score = - self._alphabeta(board, depth-1-r, -alpha-1, -alpha, ply=ply+1, move_index=idx)
                if score > alpha:
                    score = - self._alphabeta(board, depth-1, -beta, -alpha, ply=ply+1, move_index=idx)
            else:
                score = - self._alphabeta(board, depth-1, -beta, -alpha, ply=ply+1, move_index=idx)
            board._undo(mv, captured)
            if score > best:
                best = score
                best_mv = mv
            if best > alpha:
                alpha = best
            if alpha >= beta:
                if not is_capture:
                    if getattr(search_config, 'USE_KILLER_MOVES', True):
                        self._update_killers(mv, ply)
                    if getattr(search_config, 'USE_HISTORY', True):
                        self._update_history(move=mv, side=side_before, depth=depth)
                self.perf.beta_cutoffs += 1
                self.perf.prunes += (len(moves) - idx - 1)
                break
        if self.tt is not None:
            flag = TT_EXACT
            if best <= alpha_orig:
                flag = TT_UPPER
            elif best >= beta:
                flag = TT_LOWER
            self.tt.store(board.hash, depth, flag, best, move=best_mv)
        return best

    def _quiescence(self, board, alpha, beta):
        self.perf.q_nodes += 1
        stand_pat = self.eval.evaluate(board)
        if stand_pat >= beta:
            return stand_pat
        if alpha < stand_pat:
            alpha = stand_pat
        moves = board.generate_capture_moves()
        scored = []
        for mv in moves:
            s = see(board, mv)
            if s < 0:
                continue
            scored.append((s * 1000 + mvv_lva(board, mv), mv))
        scored.sort(reverse=True)
        for _, mv in scored:
            captured = board._do(mv)
            score = - self._quiescence(board, -beta, -alpha)
            board._undo(mv, captured)
            if score >= beta:
                return score
            if score > alpha:
                alpha = score
        return alpha

    def _order_moves(self, board, moves, tt_move=None, ply: int=0):
        scored = []
        use_policy = (self.policy is not None) and getattr(search_config, 'USE_POLICY_NET_ORDERING', False)
        policy_scores = None
        if use_policy:
            try:
                policy_scores = self.policy.score_moves(board, moves)
            except Exception as e:
                print(f'[policy] infer failed: {e}')
                use_policy = False
        for mv in moves:
            score = 0.0
            if tt_move is not None and mv == tt_move:
                score += 1_000_000.0
            fc, fr, tc, tr = mv
            if board._get(tc, tr) != EMPTY:
                score += 10_000.0 + mvv_lva(board, mv)
                score += max(0, see(board, mv)) * 10.0
            else:
                if use_policy and policy_scores is not None:
                    score += 5_000.0 + float(policy_scores.get(mv, 0.0))
                else:
                    if getattr(search_config, 'USE_KILLER_MOVES', True):
                        k1, k2 = self.killers[ply]
                        if mv == k1:
                            score += 5_000.0
                        elif mv == k2:
                            score += 4_000.0
                    if getattr(search_config, 'USE_HISTORY', True):
                        move_id = self._move_id(mv)
                        score += self.history.get((board.side_to_move, move_id), 0)
            scored.append((score, mv))
        scored.sort(reverse=True)
        return [mv for _, mv in scored]

    def _move_id(self, mv):
        fc, fr, tc, tr = mv
        return (fr*9+fc) * 90 + (tr*9+tc)

    def _update_killers(self, mv, ply):
        if ply < 0 or ply >= self.max_ply:
            return
        k1, k2 = self.killers[ply]
        if k1 == mv or k2 == mv:
            return
        self.killers[ply][1] = self.killers[ply][0]
        self.killers[ply][0] = mv

    def _update_history(self, move, side, depth):
        move_id = self._move_id(move)
        key = (side, move_id)
        bonus = depth * depth
        self.history[key] = self.history.get(key, 0) + bonus
