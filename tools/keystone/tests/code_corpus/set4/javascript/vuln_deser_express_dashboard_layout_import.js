const express = require('express');
const serialize = require('node-serialize');
const layouts = require('../stores/layoutStore');

const app = express();
app.use(express.json({ limit: '256kb' }));

app.post('/api/dashboards/:id/layout/import', async (req, res) => {
  const { snapshot } = req.body;
  if (typeof snapshot !== 'string') {
    return res.status(400).json({ error: 'snapshot must be a string' });
  }
  const decoded = Buffer.from(snapshot, 'base64').toString('utf8');
  const layout = serialize.unserialize(decoded);
  await layouts.save(req.params.id, layout.widgets || []);
  res.json({ imported: (layout.widgets || []).length });
});

module.exports = app;
