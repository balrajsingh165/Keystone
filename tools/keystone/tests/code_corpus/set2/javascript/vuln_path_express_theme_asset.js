const express = require('express');
const fs = require('fs');
const path = require('path');

const router = express.Router();
const THEME_ROOT = '/srv/app/themes';

router.get('/themes/:theme/asset', (req, res) => {
  const assetName = req.query.file || 'style.css';
  const assetPath = path.join(THEME_ROOT, req.params.theme, assetName);
  fs.readFile(assetPath, (err, data) => {
    if (err) {
      return res.status(404).json({ error: 'asset not found' });
    }
    res.type('application/octet-stream').send(data);
  });
});

module.exports = router;
