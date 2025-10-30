from src.ui.tk_gui import TkChess

if __name__ == '__main__':
    app = TkChess(strategy='alpha_beta', ai_play_black=True)
    app.loop()
