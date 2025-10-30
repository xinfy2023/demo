import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / 'src'))

import unittest
from engine.board import Board
from engine.evaluation.see import see
from common.constants import *

class TestSEE(unittest.TestCase):
    def setUp(self):
        self.b = Board()
        for r in range(BOARD_ROWS):
            for c in range(BOARD_COLS):
                self.b._set(c, r, EMPTY)
        self.b.side_to_move = RED

    def test_cannon_capture_with_screen(self):
        self.b._set(4,4, RED*C)
        self.b._set(4,5, RED*P)
        self.b._set(4,6, BLACK*R)
        mv = (4,4,4,6)
        self.assertGreaterEqual(see(self.b, mv), 300)

    def test_losing_capture(self):
        self.b._set(4,4, RED*R)
        self.b._set(4,5, BLACK*P)
        self.b._set(4,6, BLACK*R)
        mv = (4,4,4,5)
        self.assertLess(see(self.b, mv), 0)

    def test_equal_rook_exchange(self):
        self.b._set(4,4, RED*R)
        self.b._set(4,5, BLACK*R)
        self.b._set(4,6, BLACK*R)
        mv = (4,4,4,5)
        self.assertTrue(abs(see(self.b, mv)) <= 50)

if __name__ == '__main__':
    unittest.main()
