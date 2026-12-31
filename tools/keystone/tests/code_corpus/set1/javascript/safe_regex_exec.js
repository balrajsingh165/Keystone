const express = require("express");
const app = express();

app.get("/range", (req, res) => {
  const match = /^(\d+)-(\d+)$/.exec(req.query.range);
  if (!match) return res.status(400).end();
  res.json({ from: Number(match[1]), to: Number(match[2]) });
});
