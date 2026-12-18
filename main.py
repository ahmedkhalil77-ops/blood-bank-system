from backend.startup import init_app
from gui.login import login_screen

if __name__ == "__main__":
    init_app()
    login_screen().run()