const express = require("express");
const app = express();
const ALLOWED_PATHS = new Set(["/", "/account", "/orders"]);

app.get("/login/done", (req, res) => {
  const target = ALLOWED_PATHS.has(req.query.next) ? req.query.next : "/";
  res.redirect(target);
});
