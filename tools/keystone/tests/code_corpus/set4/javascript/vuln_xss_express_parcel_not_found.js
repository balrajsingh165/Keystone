const express = require('express');
const parcels = require('./parcelStore');

const router = express.Router();

function renderMissing(reference) {
  return [
    '<!doctype html><html><head><title>Tracking</title></head><body>',
    '<h1>We could not find that parcel</h1>',
    '<p>No parcel is registered under reference <strong>' + reference + '</strong>.</p>',
    '<a href="/track">Try another reference</a>',
    '</body></html>',
  ].join('\n');
}

router.get('/track/result', async (req, res) => {
  const reference = req.query.ref;
  const parcel = await parcels.findByReference(reference);
  if (!parcel) {
    return res.status(404).send(renderMissing(reference));
  }
  res.render('tracking/result', { parcel });
});

module.exports = router;
