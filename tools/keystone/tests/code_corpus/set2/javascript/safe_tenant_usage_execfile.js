const { execFile } = require('child_process');
const { promisify } = require('util');
const path = require('path');

const run = promisify(execFile);
const DATA_ROOT = '/srv/tenants';

module.exports = async function (fastify) {
  fastify.get('/tenants/:tenant/usage', async (request, reply) => {
    const tenant = request.params.tenant;
    if (!/^[a-z0-9]{1,32}$/.test(tenant)) {
      return reply.code(400).send({ error: 'invalid tenant' });
    }
    const { stdout } = await run('du', ['-sk', '--', path.join(DATA_ROOT, tenant)]);
    return { tenant, kilobytes: Number(stdout.split('\t')[0]) };
  });
};
