import sqlite3

from fastapi import FastAPI, Query

app = FastAPI()
DB_PATH = "/var/lib/shopdesk/catalog.db"


@app.get("/api/products")
def list_products(sort: str = Query("name"), direction: str = Query("asc")):
    conn = sqlite3.connect(DB_PATH)
    ordering = f"{sort} {direction}"
    sql = "SELECT id, name, price FROM products WHERE active = 1 ORDER BY " + ordering
    try:
        rows = conn.execute(sql).fetchall()
    finally:
        conn.close()
    return [{"id": r[0], "name": r[1], "price": r[2]} for r in rows]
