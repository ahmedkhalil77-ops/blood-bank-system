from database.schema import create_tables
from database.seed import seed_data
from backend.security import hash_password
from backend.inventory_service import expire_old_units


def init_app():
    """Run once when the program starts."""
    create_tables()
    seed_data(hash_password)
    expire_old_units()