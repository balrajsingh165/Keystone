const express = require("express");
const app = express();

app.get("/calc", (req, res) => {
  let expression = "";
  expression += req.query.a;
  expression += " + ";
  expression += req.query.b;
  const result = eval(expression);
  res.json({ result });
});
