from config import search_config
from src.engine.search.alpha_beta import AlphaBetaSearch
from src.engine.evaluation.stage_eval import StageEvaluator
import json, os
from pathlib import Path

class SearchStrategy:
    @staticmethod
    def get_searcher(strategy_type: str = None):
        strategy = strategy_type or search_config.DEFAULT_STRATEGY
        if strategy == "alpha_beta":
            eval_inst = None
            try:
                base = Path(__file__).resolve().parents[3]
                path = base / "res" / "models" / "light_mlp" / "stage_eval_weights.json"
                if path.exists():
                    with path.open("r", encoding="utf-8") as f:
                        data = json.load(f)
                    eval_inst = StageEvaluator(data.get("weights", {}))
            except Exception:
                eval_inst = None
            return AlphaBetaSearch(
                depth=search_config.MAX_DEPTH,
                use_tt=search_config.USE_TT,
                move_orderer=None,
                evaluator=eval_inst
            )
        elif strategy == "hybrid":
            try:
                from src.learning.inferencer import MoveOrderInferencer
                move_orderer = MoveOrderInferencer(model_path=search_config.LEARNING_MODEL_PATH)
            except Exception:
                move_orderer = None
            return AlphaBetaSearch(
                depth=search_config.MAX_DEPTH,
                use_tt=search_config.USE_TT,
                move_orderer=move_orderer
            )
        elif strategy == "mcts":
            from src.engine.search.mcts import MCTSSearch
            return MCTSSearch(sim_count=search_config.MCTS_SIM_COUNT)
        else:
            raise ValueError(f"不支持的搜索策略：{strategy}")
