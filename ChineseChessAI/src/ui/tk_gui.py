import tkinter as tk
from tkinter import messagebox
from src.engine import ChessEngine
from src.engine.board import Board
from src.common.constants import *

CELL = 64
PADDING = 40
BOARD_W = BOARD_COLS * CELL
BOARD_H = BOARD_ROWS * CELL

PIECE_TEXT = {K:'K', R:'R', N:'N', C:'C', E:'E', A:'A', P:'P'}

class TkChess:
    def __init__(self, strategy=None, ai_play_black=True):
        self.engine = ChessEngine(strategy_type=strategy)
        self.board = self.engine.board
        self.ai_play_black = ai_play_black
        self.root = tk.Tk()
        self.root.title('ChineseChessAI - Tk GUI')
        self.canvas = tk.Canvas(self.root, width=BOARD_W + 2*PADDING, height=BOARD_H + 2*PADDING, bg='white')
        self.canvas.pack()
        self.status = tk.Label(self.root, text='Ready')
        self.status.pack(fill='x')
        self.sel = None  # (c,r)
        self.canvas.bind('<Button-1>', self.on_click)
        self.draw()

    def grid_to_xy(self, c, r):
        x = PADDING + c * CELL + CELL//2
        y = PADDING + r * CELL + CELL//2
        return x, y

    def draw(self):
        self.canvas.delete('all')
        # draw grid
        for i in range(BOARD_COLS):
            x0 = PADDING + i*CELL + CELL//2
            y0 = PADDING + CELL//2
            y1 = PADDING + BOARD_H - CELL//2
            self.canvas.create_line(x0, y0, x0, y1, fill='#333')
        for j in range(BOARD_ROWS):
            y0 = PADDING + j*CELL + CELL//2
            x0 = PADDING + CELL//2
            x1 = PADDING + BOARD_W - CELL//2
            self.canvas.create_line(x0, y0, x1, y0, fill='#333')
        # draw river text
        self.canvas.create_text(PADDING + BOARD_W//2, PADDING + 5*CELL - CELL//2, text='楚河  汉界', fill='#aaa')
        # draw pieces
        for r in range(BOARD_ROWS):
            for c in range(BOARD_COLS):
                pc = self.board._get(c, r)
                if pc == EMPTY:
                    continue
                col = 'red' if pc > 0 else 'black'
                x,y = self.grid_to_xy(c, r)
                self.canvas.create_oval(x-24,y-24,x+24,y+24, fill='#f8f8f8', outline=col, width=2)
                t = PIECE_TEXT[abs(pc)]
                self.canvas.create_text(x, y, text=t, fill=col, font=('Arial', 16, 'bold'))
        # selection highlight
        if self.sel:
            x,y = self.grid_to_xy(*self.sel)
            self.canvas.create_oval(x-28,y-28,x+28,y+28, outline='blue', width=2)

    def on_click(self, event):
        c = (event.x - PADDING) // CELL
        r = (event.y - PADDING) // CELL
        if not (0 <= c < BOARD_COLS and 0 <= r < BOARD_ROWS):
            return
        if self.sel is None:
            pc = self.board._get(c, r)
            if pc == EMPTY:
                return
            if (pc > 0 and self.board.side_to_move != RED) or (pc < 0 and self.board.side_to_move != BLACK):
                return
            if self.ai_play_black and self.board.side_to_move != RED:
                return
            self.sel = (c, r)
            self.draw()
            return
        else:
            fc, fr = self.sel
            mv = (fc, fr, c, r)
            legal = self.board.generate_legal_moves()
            if mv in legal:
                self.board.make_move(mv)
                self.status.config(text=f'Human move: {Board.move_to_ucci(mv)}')
                self.sel = None
                self.draw()
                self.root.after(50, self.ai_move)  # AI move
            else:
                # reselect
                pc = self.board._get(c, r)
                if pc != EMPTY and ((pc > 0 and self.board.side_to_move==RED) or (pc < 0 and self.board.side_to_move==BLACK)):
                    self.sel = (c, r)
                else:
                    self.sel = None
                self.draw()

    def ai_move(self):
        if self.ai_play_black and self.board.side_to_move == BLACK:
            mv = self.engine.searcher.search(self.board)
            if mv is None:
                messagebox.showinfo('Game Over', 'AI has no legal moves')
                return
            self.board.make_move(mv)
            self.status.config(text=f'AI move: {Board.move_to_ucci(mv)}')
            self.draw()

    def loop(self):
        self.root.mainloop()

if __name__ == '__main__':
    app = TkChess(strategy='alpha_beta', ai_play_black=True)
    app.loop()
