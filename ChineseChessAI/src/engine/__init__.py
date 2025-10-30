from .search.search_strategy import SearchStrategy
from .board import Board

class ChessEngine:
    def __init__(self, strategy_type=None):
        self.board = Board()
        self.searcher = SearchStrategy.get_searcher(strategy_type)
