const Router = require('@koa/router');
const accounts = require('./accounts');

const router = new Router();

function localPathOrDefault(target) {
  const ok = typeof target === 'string'
    && /^\/[A-Za-z0-9_\-./]*$/.test(target)
    && !target.startsWith('//');
  return ok ? target : '/dashboard';
}

router.post('/session', async (ctx) => {
  const { username, password } = ctx.request.body;
  const user = await accounts.verify(username, password);
  if (!user) {
    ctx.throw(401, 'invalid credentials');
  }
  ctx.session.userId = user.id;
  ctx.redirect(localPathOrDefault(ctx.query.continue));
});

module.exports = router;
