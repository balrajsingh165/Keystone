const express = require("express");
const { execSync } = require("child_process");
const app = express();

function convert(file) {
  const command = `convert ${file} /tmp/out.png`;
  return execSync(command);
}

app.post("/convert", (req, res) => {
  res.send(convert(req.body.file));
});
