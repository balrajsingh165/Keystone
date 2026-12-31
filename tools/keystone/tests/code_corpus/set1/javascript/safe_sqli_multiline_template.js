const express = require("express");
const db = require("./db");
const app = express();

app.get("/users", async (req, res) => {
  const name = req.query.name;
  const sql = `SELECT id, name
    FROM users
    WHERE name = $1`;
  const rows = await db.query(sql, [name]);
  res.json(rows);
});
