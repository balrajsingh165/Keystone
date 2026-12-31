const express = require("express");
const axios = require("axios");
const app = express();

app.post("/webhook/test", async (req, res) => {
  const options = { timeout: 5000 };
  options.url = req.body.url;
  const response = await axios.get(options.url, options);
  res.json(response.data);
});
