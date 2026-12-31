const { exec } = require('child_process');
const util = require('util');

const run = util.promisify(exec);

module.exports = async function (fastify) {
  fastify.get('/repos/:repo/history', async (request) => {
    const branch = request.query.branch || 'main';
    const gitDir = `/srv/git/${request.params.repo}.git`;
    const { stdout } = await run(
      `git --git-dir=${gitDir} log --oneline -n 20 ${branch}`
    );
    return { commits: stdout.trim().split('\n') };
  });
};
