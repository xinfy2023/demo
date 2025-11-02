from src.ui.tk_gui import TkChess, show_startup_dialog

if __name__ == '__main__':
    strategy = show_startup_dialog()
    app = TkChess(strategy=strategy, ai_play_black=True)
    app.loop()
