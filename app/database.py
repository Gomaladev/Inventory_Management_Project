import sqlite3
from flask import g

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect("instance/inventory.db")
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db(e=None):
    db = g.pop("db", None)
    if db:
        db.close()

def init_db(app):
    with app.app_context():
        db = get_db()
        db.executescript("""
            CREATE TABLE IF NOT EXISTS Product (
                product_id TEXT PRIMARY KEY,
                name TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS Location (
                location_id TEXT PRIMARY KEY,
                name TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS ProductMovement (
                movement_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                from_location TEXT,
                to_location TEXT,
                product_id TEXT,
                qty INTEGER
            );
        """)
        db.commit()

    app.teardown_appcontext(close_db)