const express = require('express');
const { Pool } = require('pg');

const pool = new Pool({ connectionString: process.env.DATABASE_URL });
const router = express.Router();

router.get('/newsletter/confirm', async (req, res, next) => {
  const token = String(req.query.token || '');
  const source = String(req.query.utm_source || 'direct');
  try {
    const result = await pool.query(
      'UPDATE newsletter_subscriptions SET confirmed_at = now(), source = $2 WHERE confirm_token = $1 AND confirmed_at IS NULL',
      [token, source],
    );
    if (result.rowCount === 0) {
      return res.redirect('/newsletter/link-expired');
    }
    res.redirect('/newsletter/confirmed');
  } catch (err) {
    next(err);
  }
});

module.exports = router;
