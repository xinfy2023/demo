

RED = 1
BLACK = -1
EMPTY = 0

K = 1  

R = 2  

N = 3  

C = 4  

E = 5  

A = 6  

P = 7  

MATERIAL = {
    K: 100000,
    R: 500,
    N: 275,
    C: 300,
    E: 120,
    A: 120,
    P: 60,
}

BOARD_COLS = 9
BOARD_ROWS = 10

FILES = 'abcdefghi'
RANKS = '0123456789'  

def to_index(col: int, row: int) -> int:
    return row * BOARD_COLS + col

def from_index(idx: int):
    return idx % BOARD_COLS, idx // BOARD_COLS

def in_bounds(col: int, row: int) -> bool:
    return 0 <= col < BOARD_COLS and 0 <= row < BOARD_ROWS

def cr_to_ucci(col: int, row: int) -> str:
    return f"{FILES[col]}{RANKS[row]}"

def ucci_to_cr(s: str):
    col = FILES.index(s[0])
    row = RANKS.index(s[1])
    return col, row
