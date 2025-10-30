# Piece and color constants for Chinese chess
RED = 1
BLACK = -1
EMPTY = 0

# Piece types
K = 1  # King (Shuai/Jiang)
R = 2  # Rook (Che)
N = 3  # Knight (Ma)
C = 4  # Cannon (Pao)
E = 5  # Elephant/Bishop (Xiang)
A = 6  # Advisor/Mandarin (Shi)
P = 7  # Pawn/Soldier (Bing/Zu)

# Material values (basic, will be refined in evaluation)
MATERIAL = {
    K: 100000,
    R: 500,
    N: 275,
    C: 300,
    E: 120,
    A: 120,
    P: 60,
}

# Board dimensions
BOARD_COLS = 9
BOARD_ROWS = 10

# UCCI helpers
FILES = 'abcdefghi'
RANKS = '0123456789'  # y from top(0) to bottom(9)

def to_index(col: int, row: int) -> int:
    return row * BOARD_COLS + col

def from_index(idx: int):
    return idx % BOARD_COLS, idx // BOARD_COLS

def in_bounds(col: int, row: int) -> bool:
    return 0 <= col < BOARD_COLS and 0 <= row < BOARD_ROWS

def cr_to_ucci(col: int, row: int) -> str:
    return f"{FILES[col]}{RANKS[row]}"

def ucci_to_cr(s: str):
    # expects like 'a0'..'i9'
    col = FILES.index(s[0])
    row = RANKS.index(s[1])
    return col, row
