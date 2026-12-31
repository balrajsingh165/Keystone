const express = require('express');
const { loadRecentEvents } = require('../repositories/events');

const router = express.Router();

function compileCondition(source) {
  return new Function('event', 'thresholds', `"use strict"; return (${source});`);
}

router.post('/alert-rules/test', async (req, res) => {
  const { condition, thresholds = {}, stream } = req.body;
  if (typeof condition !== 'string' || condition.length > 500) {
    return res.status(400).json({ error: 'condition must be a string of at most 500 characters' });
  }

  let matches;
  try {
    const predicate = compileCondition(condition);
    const events = await loadRecentEvents(stream, 200);
    matches = events.filter((event) => predicate(event, thresholds));
  } catch (err) {
    return res.status(422).json({ error: err.message });
  }
  res.json({ matched: matches.length, sample: matches.slice(0, 5) });
});

module.exports = router;
