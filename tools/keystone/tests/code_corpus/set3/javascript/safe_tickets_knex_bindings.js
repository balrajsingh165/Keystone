const express = require('express');
const knex = require('../db/knex');

const router = express.Router();
const SORTABLE = new Map([
  ['updated', 'updated_at'],
  ['created', 'created_at'],
  ['priority', 'priority_rank'],
]);

async function findArchivedTickets({ status, sortColumn, limit }) {
  return knex('support_tickets')
    .select('id', 'subject', 'status', 'assignee', 'updated_at')
    .whereRaw('status = ? AND archived_at IS NOT NULL', [status])
    .orderBy(sortColumn, 'desc')
    .limit(limit);
}

router.get('/tickets/archive', async (req, res, next) => {
  try {
    const limit = Math.min(parseInt(req.query.limit, 10) || 25, 100);
    const sortColumn = SORTABLE.get(String(req.query.sort)) || 'updated_at';
    const rows = await findArchivedTickets({ status: String(req.query.status || 'closed'), sortColumn, limit });
    res.json({ tickets: rows });
  } catch (err) {
    next(err);
  }
});

module.exports = router;
