import argparse
from statistics import mean

from config import search_config
from src.engine.board import Board
from src.engine.search.alpha_beta import AlphaBetaSearch
from src.engine.evaluation.stage_eval import StageEvaluator
from src.engine.evaluation.static_eval import StaticEvaluator

def play_match(a, b, games=6, max_plies=120):
    wins = draws = losses = 0
    nps_list = []
    tt_hits = []
    for g in range(games):
        bd = Board()
        start_side = 1 if g % 2 == 0 else -1
        bd.side_to_move = start_side
        for _ in range(max_plies):
            s = a if bd.side_to_move == start_side else b
            mv = s.search(bd)
            if mv is None:
                if bd.side_to_move != start_side: wins += 1
                else: losses += 1
                break
            perf = s.perf.summary()
            if perf["elapsed_sec"] > 0:
                nps_list.append(perf["nps"])
                tt_hits.append(perf["tt_hits"])
            bd.make_move(mv)
        else:
            draws += 1
    return wins, draws, losses, (mean(nps_list) if nps_list else 0), (mean(tt_hits) if tt_hits else 0)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--games', type=int, default=6)
    ap.add_argument('--depth', type=int, default=3)
    args = ap.parse_args()
    # full
    search_config.USE_LMR = True; search_config.USE_KILLER_MOVES = True; search_config.USE_HISTORY = True
    full = AlphaBetaSearch(depth=args.depth, evaluator=StageEvaluator())
    # no heuristics
    search_config.USE_LMR = False; search_config.USE_KILLER_MOVES = False; search_config.USE_HISTORY = False
    noheur = AlphaBetaSearch(depth=args.depth, evaluator=StageEvaluator())
    # static only
    search_config.USE_LMR = True; search_config.USE_KILLER_MOVES = True; search_config.USE_HISTORY = True
    static = AlphaBetaSearch(depth=args.depth, evaluator=StaticEvaluator())
    for name, a, b in [
        ("full vs noheur", full, noheur),
        ("full vs static", full, static),
    ]:
        w,d,l,nps,hit = play_match(a,b,games=args.games)
        print(f"{name}: {w}-{d}-{l}, avg NPS={nps:.0f}, avg TT hits={hit:.1f}")

if __name__ == '__main__':
    main()
