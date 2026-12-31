import sqlite3

TABLE = "audit_log"


def purge(connection: sqlite3.Connection, before: str) -> None:
    connection.execute("DELETE FROM " + TABLE + " WHERE created < ?", (before,))
