const express = require('express');
const accounts = require('./accounts');

const router = express.Router();

router.post('/login', async (req, res) => {
  const { username, password } = req.body;
  const user = await accounts.verify(username, password);
  if (!user) {
    return res.status(401).render('login', { error: 'Invalid credentials' });
  }
  req.session.userId = user.id;
  const destination = req.query.continue || '/dashboard';
  res.redirect(destination);
});

module.exports = router;
