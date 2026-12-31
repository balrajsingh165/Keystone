const fastify = require('fastify')({ logger: true });
const path = require('path');
const { execFile } = require('child_process');
const { promisify } = require('util');

const run = promisify(execFile);
const SITES_ROOT = '/data/sites';
const SITE_ID = /^[0-9a-f]{12}$/;

fastify.post('/sites/:siteId/snapshot', async (request, reply) => {
  const { siteId } = request.params;
  if (!SITE_ID.test(siteId)) {
    return reply.code(400).send({ error: 'malformed site id' });
  }
  const dest = path.join('/data/snapshots', `${siteId}-${Date.now()}.tar.gz`);
  await run('tar', ['-czf', dest, '-C', SITES_ROOT, siteId], { timeout: 60000 });
  return reply.code(201).send({ snapshot: path.basename(dest) });
});

module.exports = fastify;
