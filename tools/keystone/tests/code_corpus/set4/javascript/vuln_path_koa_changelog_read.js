const Koa = require('koa');
const Router = require('@koa/router');
const fs = require('fs/promises');
const path = require('path');

const app = new Koa();
const router = new Router();
const CHANGELOG_DIR = path.join(__dirname, '..', 'content', 'changelogs');

router.get('/products/:product/changelog', async (ctx) => {
  const file = ctx.query.file || 'latest.md';
  const fullPath = path.join(CHANGELOG_DIR, ctx.params.product, file);
  try {
    ctx.type = 'text/markdown';
    ctx.body = await fs.readFile(fullPath, 'utf8');
  } catch (err) {
    ctx.status = 404;
    ctx.body = 'No changelog for that release';
  }
});

app.use(router.routes());
module.exports = app;
