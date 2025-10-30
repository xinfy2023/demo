import sys
import json
import random
import time
import argparse
from typing import Dict, List
from pathlib import Path

import pathlib, sys
# add project root to sys.path
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from config import search_config  # noqa: F401
from src.engine.board import Board
from src.engine.search.alpha_beta import AlphaBetaSearch
from src.engine.evaluation.stage_eval import StageEvaluator
from src.engine.evaluation.static_eval import StaticEvaluator

class WeightTuner:
    def __init__(self, games_per_eval: int = 8, depth: int = 2, sigma: float = 5.0, seed: int = 42):
        self.games_per_eval = games_per_eval
        self.depth = depth
        self.sigma = sigma
        random.seed(seed)

    def get_param_vector(self, w: Dict[str, float], keys: List[str]) -> List[float]:
        return [float(w[k]) for k in keys]

    def vec_to_weights(self, vec: List[float], keys: List[str]) -> Dict[str, float]:
        return {k: float(v) for k, v in zip(keys, vec)}

    def perturb(self, vec: List[float], sigma: float) -> List[float]:
        return [v + random.gauss(0, sigma) for v in vec]

    def evaluate_weights(self, weights: Dict[str, float]) -> float:
        stage_eval = StageEvaluator(weights)
        static_eval = StaticEvaluator()
        a = AlphaBetaSearch(depth=self.depth, evaluator=stage_eval)
        b = AlphaBetaSearch(depth=self.depth, evaluator=static_eval)
        wins = 0.0
        games = self.games_per_eval
        for g in range(games):
            res = self.play_game(a, b, start_side=1 if g % 2 == 0 else -1)
            wins += res
        return wins / games

    def play_game(self, a: AlphaBetaSearch, b: AlphaBetaSearch, start_side: int = 1, max_plies: int = 120) -> float:
        board = Board()
        board.side_to_move = start_side
        for _ in range(max_plies):
            searcher = a if board.side_to_move == start_side else b
            mv = searcher.search(board)
            if mv is None:
                return 1.0 if board.side_to_move != start_side else 0.0
            board.make_move(mv)
        return 0.5

    def tune(self, init_weights: Dict[str, float], keys: List[str], iterations: int = 10, lambda_: int = 6) -> Dict[str, float]:
        best_vec = self.get_param_vector(init_weights, keys)
        best_score = self.evaluate_weights(self.vec_to_weights(best_vec, keys))
        print(f"init score={best_score:.3f}")
        for it in range(iterations):
            cand = []
            for _ in range(lambda_):
                v = self.perturb(best_vec, self.sigma)
                w = self.vec_to_weights(v, keys)
                s = self.evaluate_weights(w)
                cand.append((s, v))
            cand.sort(reverse=True, key=lambda x: x[0])
            if cand[0][0] >= best_score:
                best_score, best_vec = cand[0]
            self.sigma *= 0.95
            print(f"iter {it+1}: best={best_score:.3f}, sigma={self.sigma:.2f}")
        return self.vec_to_weights(best_vec, keys)

def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--iterations", type=int, default=10)
    ap.add_argument("--lambda_", type=int, default=6)
    ap.add_argument("--games", type=int, default=8)
    ap.add_argument("--depth", type=int, default=2)
    ap.add_argument("--sigma", type=float, default=5.0)
    ap.add_argument("--out", type=str, default="res/models/light_mlp/stage_eval_weights.json")
    ap.add_argument("--fast", action="store_true", help="Run a quick single-iteration tune for demo")
    return ap.parse_args()

def main():
    args = parse_args()
    if args.fast:
        args.iterations = 1
        args.lambda_ = 2
        args.games = 2
        args.depth = max(1, args.depth)
        print("[FAST MODE] iterations=1, lambda=2, games=2, depth=", args.depth)
    default_w = StageEvaluator().get_weights()
    keys = sorted(default_w.keys())
    tuner = WeightTuner(games_per_eval=args.games, depth=args.depth, sigma=args.sigma)
    best = tuner.tune(default_w, keys, iterations=args.iterations, lambda_=args.lambda_)
    here = Path(__file__).resolve()
    proj_root = here.parents[2]
    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = proj_root / out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out = {
        "keys": keys,
        "weights": best,
        "time": time.time(),
        "meta": {
            "iterations": args.iterations,
            "lambda": args.lambda_,
            "games": args.games,
            "depth": args.depth,
            "sigma_final": tuner.sigma,
        }
    }
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"saved tuned weights to {out_path}")

if __name__ == "__main__":
    main()

