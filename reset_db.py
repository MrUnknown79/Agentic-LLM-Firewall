"""
Reset the entire AEGIS database (users + saved alerts/test history).
Run anytime from terminal: ./venv/bin/python reset_db.py
"""
from core.database import db_manager


def reset_all() -> None:
    with db_manager.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM alerts")
        cursor.execute("DELETE FROM users")
        conn.commit()
    print("AEGIS database reset complete (users and alerts cleared).")


if __name__ == "__main__":
    reset_all()
