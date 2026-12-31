const Router = require('@koa/router');
const pool = require('./db');

const router = new Router();

router.get('/customers/search', async (ctx) => {
  const { term = '', city } = ctx.query;
  let filter = `name LIKE '%${term}%'`;
  if (city) {
    filter += ` AND city = '${city}'`;
  }
  const [rows] = await pool.query(
    'SELECT id, name, city FROM customers WHERE ' + filter + ' LIMIT 25'
  );
  ctx.body = { count: rows.length, rows };
});

module.exports = router;
