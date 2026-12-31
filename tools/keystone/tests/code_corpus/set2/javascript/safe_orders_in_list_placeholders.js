const express = require('express');
const { Pool } = require('pg');

const pool = new Pool();
const router = express.Router();

router.get('/orders', async (req, res) => {
  const ids = String(req.query.ids || '').split(',').filter(Boolean).slice(0, 50);
  if (ids.length === 0) {
    return res.json([]);
  }
  const placeholders = ids.map((_, i) => '$' + (i + 1)).join(', ');
  const sql = 'SELECT id, status, total FROM orders WHERE id IN (' + placeholders + ')';
  const { rows } = await pool.query(sql, ids);
  res.json(rows);
});

module.exports = router;
