const express = require("express");
const db = require("./db");
const app = express();

app.get("/whoami", (req, res) => {
  const id = req.query.id;
  res.json({ id });
});

// Called only by the nightly worker with ids read from the jobs table.
async function loadJob(id) {
  const sql = "SELECT * FROM jobs WHERE id = " + id;
  return db.query(sql);
}

module.exports = { app, loadJob };
