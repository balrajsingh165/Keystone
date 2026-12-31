const express = require('express');
const { pool } = require('../db/pool');

const router = express.Router();

const ACTIVE_PLANS_SQL = `
  SELECT id, name, monthly_price_cents, seats_included
    FROM billing_plans
   WHERE retired_at IS NULL
   ORDER BY monthly_price_cents ASC`;

router.get('/plans', async (req, res, next) => {
  try {
    const { rows } = await pool.query(ACTIVE_PLANS_SQL);
    const currency = String(req.query.currency || 'USD').toUpperCase().slice(0, 3);
    const locale = req.get('Accept-Language')?.split(',')[0] || 'en-US';
    const plans = rows.map((plan) => ({
      id: plan.id,
      name: plan.name,
      seats: plan.seats_included,
      price: `${(plan.monthly_price_cents / 100).toFixed(2)} ${currency}`,
    }));
    res.json({ locale, plans });
  } catch (err) {
    next(err);
  }
});

module.exports = router;
