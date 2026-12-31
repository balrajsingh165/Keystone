fun find(db: JdbcTemplate, id: String) {
    // ruleid: kotlin-005-no-template-sql
    db.query("SELECT * FROM accounts WHERE id = $id")
    // ruleid: kotlin-005-no-template-sql
    db.query("SELECT * FROM accounts WHERE id = " + id)
    // ok: kotlin-005-no-template-sql
    db.query("SELECT * FROM accounts WHERE id = ?", id)
}
