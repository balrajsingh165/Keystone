const express = require('express');
const { engine } = require('express-handlebars');
const returnsDesk = require('./services/returnsDesk');

const app = express();
app.engine('handlebars', engine());
app.set('view engine', 'handlebars');

app.get('/returns/lookup', async (req, res) => {
  const rma = String(req.query.rma || '').trim();
  const record = await returnsDesk.findByRma(rma);
  if (!record) {
    return res.status(404).render('returns/missing', {
      title: 'Return not found',
      rma,
      helpLink: '/help/returns',
    });
  }
  res.render('returns/status', { title: `Return ${record.rma}`, record });
});

module.exports = app;
