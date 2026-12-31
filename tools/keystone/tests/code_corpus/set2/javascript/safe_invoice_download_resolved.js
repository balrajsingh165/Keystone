const express = require('express');
const path = require('path');

const router = express.Router();
const INVOICE_ROOT = path.resolve('/srv/app/invoices');

router.get('/invoices/download', (req, res) => {
  const requested = String(req.query.file || '');
  const fullPath = path.resolve(INVOICE_ROOT, requested);
  if (!fullPath.startsWith(INVOICE_ROOT + path.sep)) {
    return res.status(400).json({ error: 'invalid file' });
  }
  res.download(fullPath);
});

module.exports = router;
