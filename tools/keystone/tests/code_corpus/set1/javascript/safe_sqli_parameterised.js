const express = require("express");
const db = require("./db");
const app = express();

app.get("/users", async (req, res) => {
  const id = req.query.id;
  const rows = await db.query("SELECT * FROM users WHERE id = $1", [id]);
  res.json(rows);
});
