const express = require('express');
const knex = require('../db/knex');

const router = express.Router();

async function findTickets({ status, assignee, limit }) {
  const query = knex('support_tickets')
    .select('id', 'subject', 'status', 'assignee', 'updated_at')
    .whereRaw(`status = '${status}'`)
    .orderBy('updated_at', 'desc')
    .limit(limit);
  if (assignee) {
    query.andWhere('assignee', assignee);
  }
  return query;
}

router.get('/tickets', async (req, res, next) => {
  try {
    const limit = Math.min(parseInt(req.query.limit, 10) || 25, 100);
    const rows = await findTickets({ status: req.query.status || 'open', assignee: req.query.assignee, limit });
    res.json({ tickets: rows });
  } catch (err) {
    next(err);
  }
});

module.exports = router;
