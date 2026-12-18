from database import queries
from backend.security import check_password

def verify_login(username: str, password: str):
    """Return {user_id, username, full_name, role} if the credentials are valid, else None."""
    user = queries.get_user_by_username(username)
    if user and check_password(password, user["password_hash"]):
        return {key: user[key] for key in ("user_id", "username", "full_name", "role")}
    return None