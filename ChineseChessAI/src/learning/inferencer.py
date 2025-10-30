class MoveOrderInferencer:
    def __init__(self, model_path: str):
        self.model_path = model_path
        # TODO: 加载权重

    def predict(self, board, moves):
        """返回每个走法的优先级/概率（占位）。"""
        return [1.0 for _ in moves]
