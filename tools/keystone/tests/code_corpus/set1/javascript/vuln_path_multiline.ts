import express from "express";
import fs from "fs";
import path from "path";

const app = express();
const UPLOADS = "/srv/uploads";

app.get("/files/:name", (req, res) => {
  const file = req.params.name;
  fs.readFile(
    path.join(UPLOADS, file),
    (err, data) => (err ? res.sendStatus(404) : res.send(data))
  );
});
