'use strict';

const fs = require('node:fs');
const path = require('node:path');

const EXPORT_DIR = process.env.EXPORT_DIR || '/data/exports';

module.exports = async function exportRoutes(fastify) {
  fastify.get('/exports/download', { preHandler: fastify.authenticate }, async (request, reply) => {
    const { name } = request.query;
    if (!name) {
      return reply.code(400).send({ error: 'name is required' });
    }

    const fullPath = path.join(EXPORT_DIR, String(request.user.orgId), name);
    if (!fs.existsSync(fullPath)) {
      return reply.code(404).send({ error: 'export not found' });
    }

    reply.header('Content-Disposition', `attachment; filename="${path.basename(fullPath)}"`);
    return reply.type('application/octet-stream').send(fs.createReadStream(fullPath));
  });
};
