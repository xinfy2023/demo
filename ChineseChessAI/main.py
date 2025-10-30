import argparse
from src.engine import ChessEngine
from src.engine.board import Board

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument('--strategy', default=None, help="alpha_beta | hybrid | mcts (预留)")
    return p.parse_args()


def main():
    args = parse_args()
    engine = ChessEngine(strategy_type=args.strategy)
    best_move = engine.searcher.search(engine.board)
    if best_move is None:
        print("No legal move (demo)")
    else:
        print("Best move (UCCI):", Board.move_to_ucci(best_move), best_move)
        try:
            perf = engine.searcher.perf.summary()
            print(
                f"stats: nodes={perf['nodes']}, q_nodes={perf['q_nodes']}, "
                f"tt_hits={perf['tt_hits']}, beta_cutoffs={perf['beta_cutoffs']}, "
                f"nps={perf['nps']:.0f}, t={perf['elapsed_sec']:.3f}s"
            )
        except Exception:
            pass


if __name__ == '__main__':
    main()
