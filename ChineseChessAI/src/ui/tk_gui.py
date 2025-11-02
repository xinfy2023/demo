import tkinter as tk
from tkinter import messagebox, ttk, font, filedialog
from src.engine import ChessEngine
from src.engine.board import Board
from src.common.constants import *
from PIL import Image, ImageDraw, ImageTk, ImageEnhance
import math
import os

try:
    from config.background_config import BACKGROUND_CONFIG
except ImportError:
    BACKGROUND_CONFIG = {
        'image_path': 'res/backgrounds/default.jpg',
        'opacity': 0.6,
        'enable_custom_background': True,
        'scale_mode': 'fill',
    }

CELL = 64
PADDING = 40
BOARD_W = BOARD_COLS * CELL
BOARD_H = BOARD_ROWS * CELL

PIECE_TEXT_CN = {
    K: '帅', R: '车', N: '马', C: '炮', E: '相', A: '仕', P: '兵'
}
PIECE_TEXT_CN_BLACK = {
    K: '将', R: '车', N: '马', C: '炮', E: '象', A: '士', P: '卒'
}

COLOR_SCHEME = {
    'bg': '#2C1810',           

    'board_light': '#D2A679',  

    'board_dark': '#8B6239',   

    'board_line': '#4A3520',   

    'river_text': '#6B5544',   

    'red_piece': '#C8102E',    

    'black_piece': '#1C1C1C',  

    'piece_bg': '#F5E6D3',     

    'piece_border': '#8B7355', 

    'select_glow': '#FFD700',  

    'hover_red': '#FFD700',    

    'hover_black': '#C0C0C0',  

    'card_bg': '#3A2415',      

    'card_border': '#5A4535',  

    'text_primary': '#F5E6D3', 

    'text_secondary': '#C8A882',

    'advantage_red': '#E74C3C', 

    'advantage_black': '#34495E',

}

class TkChess:
    def __init__(self, strategy=None, ai_play_black=True):
        self.engine = ChessEngine(strategy_type=strategy)
        self.board = self.engine.board
        self.ai_play_black = ai_play_black
        self.sel = None  

        self.hover = None  

        self.move_history = []  

        self.thinking = False  

        self.advantage_score = 0  

        self.last_ai_move = None  

        self.current_strategy = strategy  

        self.root = tk.Tk()
        self.root.title('中国象棋 AI - Chinese Chess')
        self.root.configure(bg=COLOR_SCHEME['bg'])

        main_frame = tk.Frame(self.root, bg=COLOR_SCHEME['bg'])
        main_frame.pack(padx=20, pady=20)

        board_card = self._create_card_frame(main_frame)
        board_card.grid(row=0, column=0, padx=10, pady=10, sticky='n')

        title_label = tk.Label(
            board_card,
            text='中国象棋 Chinese Chess',
            font=('Microsoft YaHei', 18, 'bold'),
            bg=COLOR_SCHEME['card_bg'],
            fg=COLOR_SCHEME['text_primary']
        )
        title_label.pack(pady=(10, 5))

        self.canvas = tk.Canvas(
            board_card,
            width=BOARD_W + 2*PADDING,
            height=BOARD_H + 2*PADDING,
            bg=COLOR_SCHEME['board_light'],
            highlightthickness=0
        )
        self.canvas.pack(padx=15, pady=10)
        self.canvas.bind('<Button-1>', self.on_click)
        self.canvas.bind('<Motion>', self.on_hover)

        self.status = tk.Label(
            board_card,
            text='准备就绪 Ready',
            font=('Microsoft YaHei', 10),
            bg=COLOR_SCHEME['card_bg'],
            fg=COLOR_SCHEME['text_secondary'],
            pady=8
        )
        self.status.pack(fill='x', pady=(0, 5))

        control_frame = tk.Frame(board_card, bg=COLOR_SCHEME['card_bg'])
        control_frame.pack(fill='x', pady=(0, 10), padx=15)

        strategy_label = tk.Label(
            control_frame,
            text='AI策略:',
            font=('Microsoft YaHei', 9),
            bg=COLOR_SCHEME['card_bg'],
            fg=COLOR_SCHEME['text_secondary']
        )
        strategy_label.grid(row=0, column=0, padx=(0, 5), sticky='w')

        self.strategy_var = tk.StringVar(value=strategy or 'alpha_beta')
        strategy_combo = ttk.Combobox(
            control_frame,
            textvariable=self.strategy_var,
            values=['alpha_beta', 'hybrid'],
            state='readonly',
            width=12,
            font=('Microsoft YaHei', 9)
        )
        strategy_combo.grid(row=0, column=1, padx=5, sticky='w')
        strategy_combo.bind('<<ComboboxSelected>>', self._on_strategy_change)

        bg_button = tk.Button(
            control_frame,
            text='自定义背景',
            font=('Microsoft YaHei', 9),
            bg=COLOR_SCHEME['board_dark'],
            fg=COLOR_SCHEME['text_primary'],
            activebackground=COLOR_SCHEME['select_glow'],
            relief='raised',
            borderwidth=2,
            command=self._load_custom_background
        )
        bg_button.grid(row=0, column=2, padx=5, sticky='w')

        reset_button = tk.Button(
            control_frame,
            text='重新开始',
            font=('Microsoft YaHei', 9),
            bg=COLOR_SCHEME['board_dark'],
            fg=COLOR_SCHEME['text_primary'],
            activebackground=COLOR_SCHEME['select_glow'],
            relief='raised',
            borderwidth=2,
            command=self._reset_game
        )
        reset_button.grid(row=0, column=3, padx=5, sticky='w')

        right_frame = tk.Frame(main_frame, bg=COLOR_SCHEME['bg'])
        right_frame.grid(row=0, column=1, padx=10, pady=10, sticky='n')

        eval_card = self._create_card_frame(right_frame, width=280)
        eval_card.pack(pady=(0, 15))

        eval_title = tk.Label(
            eval_card,
            text='局面评估',
            font=('Microsoft YaHei', 12, 'bold'),
            bg=COLOR_SCHEME['card_bg'],
            fg=COLOR_SCHEME['text_primary']
        )
        eval_title.pack(pady=(10, 5))

        self.eval_canvas = tk.Canvas(
            eval_card,
            width=240,
            height=40,
            bg=COLOR_SCHEME['card_bg'],
            highlightthickness=0
        )
        self.eval_canvas.pack(pady=10)

        self.eval_label = tk.Label(
            eval_card,
            text='均势 0分',
            font=('Microsoft YaHei', 10),
            bg=COLOR_SCHEME['card_bg'],
            fg=COLOR_SCHEME['text_secondary'],
            pady=5
        )
        self.eval_label.pack(pady=(0, 10))

        history_card = self._create_card_frame(right_frame, width=280)
        history_card.pack()

        history_title = tk.Label(
            history_card,
            text='走法历史',
            font=('Microsoft YaHei', 12, 'bold'),
            bg=COLOR_SCHEME['card_bg'],
            fg=COLOR_SCHEME['text_primary']
        )
        history_title.pack(pady=(10, 5))

        history_frame = tk.Frame(history_card, bg=COLOR_SCHEME['card_bg'])
        history_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))

        scrollbar = tk.Scrollbar(history_frame)
        scrollbar.pack(side='right', fill='y')

        self.history_listbox = tk.Listbox(
            history_frame,
            font=('Consolas', 9),
            bg=COLOR_SCHEME['bg'],
            fg=COLOR_SCHEME['text_primary'],
            selectbackground=COLOR_SCHEME['select_glow'],
            selectforeground=COLOR_SCHEME['bg'],
            height=20,
            width=28,
            yscrollcommand=scrollbar.set,
            relief='flat',
            borderwidth=0
        )
        self.history_listbox.pack(side='left', fill='both', expand=True)
        scrollbar.config(command=self.history_listbox.yview)

        self._create_wood_background()

        self.draw()
        self._update_evaluation()

    def _create_card_frame(self, parent, width=None):
        
        frame = tk.Frame(
            parent,
            bg=COLOR_SCHEME['card_bg'],
            relief='raised',
            borderwidth=2,
            highlightbackground=COLOR_SCHEME['card_border'],
            highlightthickness=1
        )
        if width:
            frame.config(width=width)
        return frame

    def _create_wood_background(self):
        
        width = BOARD_W + 2*PADDING
        height = BOARD_H + 2*PADDING

        if BACKGROUND_CONFIG.get('enable_custom_background', False):
            bg_path = BACKGROUND_CONFIG.get('image_path', '')
            if os.path.exists(bg_path):
                try:
                    bg_img = self._load_and_process_image(bg_path, width, height)
                    self.wood_bg = ImageTk.PhotoImage(bg_img)
                    return  

                except Exception as e:
                    print(f"加载自定义背景失败: {e}，使用默认木纹背景")

        img = Image.new('RGB', (width, height), COLOR_SCHEME['board_light'])
        draw = ImageDraw.Draw(img)

        for i in range(0, height, 8):
            darkness = int(30 * math.sin(i * 0.1))
            color_val = int(COLOR_SCHEME['board_light'][1:3], 16) - darkness
            color_val = max(0, min(255, color_val))
            color = f'#{color_val:02x}{color_val-10:02x}{color_val-20:02x}'
            draw.rectangle([(0, i), (width, i+4)], fill=color)

        self.wood_bg = ImageTk.PhotoImage(img)

    def _load_and_process_image(self, image_path, target_width, target_height):

        img = Image.open(image_path)

        if img.mode != 'RGB':
            img = img.convert('RGB')

        scale_mode = BACKGROUND_CONFIG.get('scale_mode', 'fill')

        if scale_mode == 'stretch':
            img = img.resize((target_width, target_height), Image.LANCZOS)

        elif scale_mode == 'fit':
            img.thumbnail((target_width, target_height), Image.LANCZOS)
            bg = Image.new('RGB', (target_width, target_height), '#FFFFFF')
            offset = ((target_width - img.width) // 2, (target_height - img.height) // 2)
            bg.paste(img, offset)
            img = bg

        else:

            img_ratio = img.width / img.height
            target_ratio = target_width / target_height

            if img_ratio > target_ratio:
                new_height = target_height
                new_width = int(target_height * img_ratio)
            else:
                new_width = target_width
                new_height = int(target_width / img_ratio)

            img = img.resize((new_width, new_height), Image.LANCZOS)

            left = (new_width - target_width) // 2
            top = (new_height - target_height) // 2
            img = img.crop((left, top, left + target_width, top + target_height))

        opacity = BACKGROUND_CONFIG.get('opacity', 1.0)
        if opacity < 1.0:
            base_white = Image.new('RGB', img.size, '#FFFFFF')
            img = Image.blend(base_white, img, opacity)

        return img

    def grid_to_xy(self, c, r):
        
        x = PADDING + c * CELL + CELL//2
        flipped_r = 9 - r
        y = PADDING + flipped_r * CELL + CELL//2
        return x, y

    def xy_to_grid(self, x, y):
        
        c = (x - PADDING) // CELL
        display_r = (y - PADDING) // CELL
        r = 9 - display_r
        return c, r

    def _draw_wood_board(self):
        
        pass

    def _update_evaluation(self):
        
        score = 0
        piece_values = {K: 10000, R: 600, N: 300, C: 300, E: 200, A: 200, P: 100}

        for r in range(BOARD_ROWS):
            for c in range(BOARD_COLS):
                pc = self.board._get(c, r)
                if pc != EMPTY:
                    value = piece_values.get(abs(pc), 0)
                    score += value if pc > 0 else -value

        self.advantage_score = score

        self.eval_canvas.delete('all')
        bar_width = 240
        bar_height = 30

        self.eval_canvas.create_rectangle(
            0, 5, bar_width, bar_height+5,
            fill=COLOR_SCHEME['bg'],
            outline=COLOR_SCHEME['card_border']
        )

        score_clamped = max(-3000, min(3000, score))
        ratio = (score_clamped + 3000) / 6000
        bar_x = int(ratio * bar_width)

        if score > 0:  

            self.eval_canvas.create_rectangle(
                bar_width//2, 5, bar_x, bar_height+5,
                fill=COLOR_SCHEME['advantage_red'],
                outline=''
            )
        else:  

            self.eval_canvas.create_rectangle(
                bar_x, 5, bar_width//2, bar_height+5,
                fill=COLOR_SCHEME['advantage_black'],
                outline=''
            )

        self.eval_canvas.create_line(
            bar_width//2, 5, bar_width//2, bar_height+5,
            fill=COLOR_SCHEME['text_primary'],
            width=2
        )

        if abs(score) < 50:
            text = '均势 0分'
        elif score > 0:
            text = f'红方优势 +{score}分'
        else:
            text = f'黑方优势 {score}分'

        self.eval_label.config(text=text)

    def draw(self):
        
        self.canvas.delete('all')

        self.canvas.create_image(0, 0, anchor='nw', image=self.wood_bg)

        for i in range(BOARD_COLS):
            x0 = PADDING + i*CELL + CELL//2
            y0 = PADDING + CELL//2
            y1 = PADDING + BOARD_H - CELL//2
            self.canvas.create_line(
                x0, y0, x0, y1,
                fill=COLOR_SCHEME['board_line'],
                width=2
            )

        for j in range(BOARD_ROWS):
            y0 = PADDING + j*CELL + CELL//2
            x0 = PADDING + CELL//2
            x1 = PADDING + BOARD_W - CELL//2
            self.canvas.create_line(
                x0, y0, x1, y0,
                fill=COLOR_SCHEME['board_line'],
                width=2
            )

        self.canvas.create_text(
            PADDING + BOARD_W//2,
            PADDING + 5*CELL - CELL//2,
            text='楚 河                  汉 界',
            fill=COLOR_SCHEME['river_text'],
            font=('KaiTi', 16, 'bold')
        )

        self.canvas.create_line(
            PADDING + 3*CELL + CELL//2, PADDING + 7*CELL + CELL//2,
            PADDING + 5*CELL + CELL//2, PADDING + 9*CELL + CELL//2,
            fill=COLOR_SCHEME['board_line'], width=2
        )
        self.canvas.create_line(
            PADDING + 5*CELL + CELL//2, PADDING + 7*CELL + CELL//2,
            PADDING + 3*CELL + CELL//2, PADDING + 9*CELL + CELL//2,
            fill=COLOR_SCHEME['board_line'], width=2
        )
        self.canvas.create_line(
            PADDING + 3*CELL + CELL//2, PADDING + 0*CELL + CELL//2,
            PADDING + 5*CELL + CELL//2, PADDING + 2*CELL + CELL//2,
            fill=COLOR_SCHEME['board_line'], width=2
        )
        self.canvas.create_line(
            PADDING + 5*CELL + CELL//2, PADDING + 0*CELL + CELL//2,
            PADDING + 3*CELL + CELL//2, PADDING + 2*CELL + CELL//2,
            fill=COLOR_SCHEME['board_line'], width=2
        )

        for r in range(BOARD_ROWS):
            for c in range(BOARD_COLS):
                pc = self.board._get(c, r)
                if pc == EMPTY:
                    continue

                is_red = pc > 0
                col = COLOR_SCHEME['red_piece'] if is_red else COLOR_SCHEME['black_piece']
                x, y = self.grid_to_xy(c, r)

                is_hover = (self.hover == (c, r))
                is_selected = (self.sel == (c, r))

                is_ai_last_from = False
                is_ai_last_to = False
                if self.last_ai_move:
                    fc, fr, tc, tr = self.last_ai_move
                    is_ai_last_from = (c == fc and r == fr)
                    is_ai_last_to = (c == tc and r == tr)

                base_r = 24
                piece_r = int(base_r * 1.1) if is_hover else base_r

                if is_ai_last_to:
                    for i in range(3):
                        self.canvas.create_oval(
                            x - piece_r - 8 - i*2,
                            y - piece_r - 8 - i*2,
                            x + piece_r + 8 + i*2,
                            y + piece_r + 8 + i*2,
                            outline='#00FF88',  

                            width=2
                        )
                elif is_ai_last_from:
                    for i in range(2):
                        self.canvas.create_oval(
                            x - piece_r - 6 - i*2,
                            y - piece_r - 6 - i*2,
                            x + piece_r + 6 + i*2,
                            y + piece_r + 6 + i*2,
                            outline='#88FFC8',  

                            width=1
                        )

                if is_selected:
                    for i in range(3):
                        self.canvas.create_oval(
                            x - piece_r - 8 - i*2,
                            y - piece_r - 8 - i*2,
                            x + piece_r + 8 + i*2,
                            y + piece_r + 8 + i*2,
                            outline=COLOR_SCHEME['select_glow'],
                            width=2
                        )

                self.canvas.create_oval(
                    x - piece_r, y - piece_r,
                    x + piece_r, y + piece_r,
                    fill=COLOR_SCHEME['piece_bg'],
                    outline=COLOR_SCHEME['piece_border'],
                    width=3  

                )

                if is_hover:
                    hover_col = COLOR_SCHEME['hover_red'] if is_red else COLOR_SCHEME['hover_black']
                    self.canvas.create_oval(
                        x - piece_r - 2, y - piece_r - 2,
                        x + piece_r + 2, y + piece_r + 2,
                        outline=hover_col,
                        width=3
                    )

                piece_dict = PIECE_TEXT_CN if is_red else PIECE_TEXT_CN_BLACK
                t = piece_dict[abs(pc)]
                self.canvas.create_text(
                    x, y,
                    text=t,
                    fill=col,
                    font=('KaiTi', 20, 'bold')
                )

        self._update_evaluation()

    def on_hover(self, event):
        
        c, r = self.xy_to_grid(event.x, event.y)

        if 0 <= c < BOARD_COLS and 0 <= r < BOARD_ROWS:
            pc = self.board._get(c, r)
            if pc != EMPTY:
                if self.hover != (c, r):
                    self.hover = (c, r)
                    self.draw()
            else:
                if self.hover is not None:
                    self.hover = None
                    self.draw()
        else:
            if self.hover is not None:
                self.hover = None
                self.draw()

    def on_click(self, event):
        c, r = self.xy_to_grid(event.x, event.y)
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
                move_str = Board.move_to_ucci(mv)
                self.move_history.append((move_str, 'red' if self.board.side_to_move == RED else 'black'))

                self.board.make_move(mv)
                self.status.config(text=f'玩家走棋: {move_str}')

                self._update_history()

                self.sel = None
                self.draw()
                self.root.after(50, self.ai_move)  

            else:
                pc = self.board._get(c, r)
                if pc != EMPTY and ((pc > 0 and self.board.side_to_move==RED) or (pc < 0 and self.board.side_to_move==BLACK)):
                    self.sel = (c, r)
                else:
                    self.sel = None
                self.draw()

    def _update_history(self):
        
        self.history_listbox.delete(0, tk.END)

        for i, (move, side) in enumerate(self.move_history):
            move_num = i + 1
            color_tag = 'red' if side == 'red' else 'black'

            prefix = '红方' if side == 'red' else '黑方'
            text = f"{move_num:2d}. {prefix}: {move}"

            self.history_listbox.insert(tk.END, text)

            if side == 'red':
                self.history_listbox.itemconfig(i, fg=COLOR_SCHEME['red_piece'])
            else:
                self.history_listbox.itemconfig(i, fg=COLOR_SCHEME['text_secondary'])

        self.history_listbox.see(tk.END)

    def ai_move(self):
        if self.ai_play_black and self.board.side_to_move == BLACK:
            self.thinking = True
            self.status.config(text='AI思考中...')
            self.root.update()

            mv = self.engine.searcher.search(self.board)

            if mv is None:
                messagebox.showinfo('游戏结束', 'AI无合法走法')
                self.thinking = False
                return

            move_str = Board.move_to_ucci(mv)
            self.move_history.append((move_str, 'black'))
            self.last_ai_move = mv  

            self.board.make_move(mv)
            self.status.config(text=f'AI走棋: {move_str}')

            self._update_history()

            self.thinking = False
            self.draw()

    def _on_strategy_change(self, event=None):
        
        new_strategy = self.strategy_var.get()
        if new_strategy != self.current_strategy:
            confirm = messagebox.askyesno(
                '更改AI策略',
                f'是否将AI策略更改为 {new_strategy}？\n这将重新开始游戏。'
            )
            if confirm:
                self.current_strategy = new_strategy
                self._reset_game()
            else:
                self.strategy_var.set(self.current_strategy)

    def _reset_game(self):
        
        self.engine = ChessEngine(strategy_type=self.current_strategy)
        self.board = self.engine.board
        self.sel = None
        self.hover = None
        self.move_history = []
        self.last_ai_move = None
        self.thinking = False
        self.advantage_score = 0

        self.history_listbox.delete(0, tk.END)

        self.draw()
        self.status.config(text=f'游戏已重置 - AI策略: {self.current_strategy}')

    def _load_custom_background(self):
        
        file_path = filedialog.askopenfilename(
            title='选择背景图片',
            filetypes=[
                ('图片文件', '*.jpg *.jpeg *.png *.bmp *.gif'),
                ('所有文件', '*.*')
            ]
        )

        if file_path:
            try:
                old_text = self.status.cget('text')
                self.status.config(text='正在加载背景...')
                self.root.update()

                BACKGROUND_CONFIG['image_path'] = file_path
                BACKGROUND_CONFIG['enable_custom_background'] = True

                self._create_wood_background()

                self.canvas.delete('all')
                self.draw()

                self.status.config(text='背景已更新 ✓')
                self.root.after(2000, lambda: self.status.config(text='准备就绪 Ready'))

            except Exception as e:
                print(f"背景加载错误: {e}")  

                self.status.config(text=f'背景加载失败: {str(e)[:30]}')
                self.root.after(3000, lambda: self.status.config(text='准备就绪 Ready'))

    def loop(self):
        self.root.mainloop()

def show_startup_dialog():
    
    dialog = tk.Tk()
    dialog.title('中国象棋 AI - 启动设置')
    dialog.geometry('400x250')
    dialog.configure(bg=COLOR_SCHEME['bg'])
    dialog.resizable(False, False)

    dialog.update_idletasks()
    width = dialog.winfo_width()
    height = dialog.winfo_height()
    x = (dialog.winfo_screenwidth() // 2) - (width // 2)
    y = (dialog.winfo_screenheight() // 2) - (height // 2)
    dialog.geometry(f'{width}x{height}+{x}+{y}')

    result = {'strategy': 'alpha_beta'}

    main_frame = tk.Frame(dialog, bg=COLOR_SCHEME['card_bg'], relief='raised', borderwidth=2)
    main_frame.pack(fill='both', expand=True, padx=20, pady=20)

    title_label = tk.Label(
        main_frame,
        text='中国象棋 AI',
        font=('Microsoft YaHei', 18, 'bold'),
        bg=COLOR_SCHEME['card_bg'],
        fg=COLOR_SCHEME['text_primary']
    )
    title_label.pack(pady=(15, 10))

    subtitle_label = tk.Label(
        main_frame,
        text='Chinese Chess AI',
        font=('Microsoft YaHei', 10),
        bg=COLOR_SCHEME['card_bg'],
        fg=COLOR_SCHEME['text_secondary']
    )
    subtitle_label.pack(pady=(0, 20))

    strategy_label = tk.Label(
        main_frame,
        text='请选择AI策略：',
        font=('Microsoft YaHei', 11),
        bg=COLOR_SCHEME['card_bg'],
        fg=COLOR_SCHEME['text_primary']
    )
    strategy_label.pack(pady=(10, 5))

    strategy_var = tk.StringVar(value='alpha_beta')

    strategies = [
        ('alpha_beta', '启发式算法 (Alpha-Beta剪枝)'),
        ('hybrid', '模型增强 (混合神经网络)')
    ]

    for value, text in strategies:
        rb = tk.Radiobutton(
            main_frame,
            text=text,
            variable=strategy_var,
            value=value,
            font=('Microsoft YaHei', 10),
            bg=COLOR_SCHEME['card_bg'],
            fg=COLOR_SCHEME['text_secondary'],
            selectcolor=COLOR_SCHEME['board_dark'],
            activebackground=COLOR_SCHEME['card_bg'],
            activeforeground=COLOR_SCHEME['text_primary']
        )
        rb.pack(anchor='w', padx=50, pady=3)

    def on_start():
        result['strategy'] = strategy_var.get()
        dialog.destroy()

    start_button = tk.Button(
        main_frame,
        text='开始游戏',
        font=('Microsoft YaHei', 11, 'bold'),
        bg=COLOR_SCHEME['board_dark'],
        fg=COLOR_SCHEME['text_primary'],
        activebackground=COLOR_SCHEME['select_glow'],
        relief='raised',
        borderwidth=3,
        command=on_start,
        width=15
    )
    start_button.pack(pady=(20, 15))

    dialog.mainloop()
    return result['strategy']

if __name__ == '__main__':
    strategy = show_startup_dialog()

    app = TkChess(strategy=strategy, ai_play_black=True)
    app.loop()
