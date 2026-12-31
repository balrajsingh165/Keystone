import sqlite3

from fastapi import FastAPI

app = FastAPI()
DB_PATH = "/var/lib/shopdesk/catalog.db"
SORT_COLUMNS = {"name": "name", "price": "price", "newest": "created_at DESC"}


@app.get("/api/catalog")
def list_catalog(sort: str = "name", category: str = "all"):
    order_by = SORT_COLUMNS.get(sort, "name")
    sql = f"SELECT id, name, price FROM products WHERE category = ? ORDER BY {order_by}"
    conn = sqlite3.connect(DB_PATH)
    try:
        rows = conn.execute(sql, (category,)).fetchall()
    finally:
        conn.close()
    return [{"id": r[0], "name": r[1], "price": r[2]} for r in rows]
