from database.db_manager import create_tables, seed_data
from GUI.login import login_screen

if __name__ == "__main__":
    create_tables()
    seed_data()
    login_screen().run()
#cmd /c "where /r C:\ g++.exe 2>nul"
#winget install -e --id BrechtSanders.WinLibs.POSIX.UCRT

##users_data = [
##           ("admin", hash_password("admin123"), "Ahmed Khalil", "Admin", 1, "2026-11-01"),
##           ("staff1", hash_password("staff123"), "Ahmed Wael", "Staff", 1, "2026-11-01"),
##     ]
##python -c "from database.db_manager import get_connection; print([dict(r) for r in get_connection().execute('SELECT username, role, is_active FROM users')])"