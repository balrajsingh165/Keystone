const express = require('express');
const { verifyEmailToken } = require('../services/accounts');

const router = express.Router();

router.get('/account/verify-email', async (req, res) => {
  const { token, returnUrl } = req.query;

  const account = await verifyEmailToken(token);
  if (!account) {
    return res.status(400).render('verify-failed');
  }

  req.session.accountId = account.id;
  const destination = returnUrl || '/welcome';
  res.writeHead(302, { Location: destination, 'Cache-Control': 'no-store' });
  res.end();
});

module.exports = router;
