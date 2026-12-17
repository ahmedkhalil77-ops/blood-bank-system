from database.db_manager import create_tables, seed_data
from GUI.login import login_screen

if __name__ == "__main__":
    create_tables()
    seed_data()
    login_screen().run()
