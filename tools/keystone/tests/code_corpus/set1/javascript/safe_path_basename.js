const express = require("express");
const path = require("path");
const app = express();
const UPLOADS = "/srv/uploads";

app.get("/files/:name", (req, res) => {
  const file = path.join(UPLOADS, path.basename(req.params.name));
  res.sendFile(file);
});
