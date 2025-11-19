def fetch_all(db, table):
    return db.execute(f"SELECT * FROM {table}").fetchall()

def fetch_one(db, table, key, value):
    return db.execute(
        f"SELECT * FROM {table} WHERE {key} = ?", (value,)
    ).fetchone()