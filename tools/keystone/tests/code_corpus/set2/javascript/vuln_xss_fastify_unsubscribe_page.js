module.exports = async function (fastify) {
  fastify.get('/newsletter/unsubscribe', async (request, reply) => {
    const { subscriber = '', list = 'weekly' } = request.query;
    await fastify.subscriptions.remove(subscriber, list);

    const parts = ['<!doctype html><html><body>', '<h1>Unsubscribed</h1>'];
    parts.push('<p>' + subscriber + ' was removed from the ' + list + ' list.</p>');
    parts.push('<a href="/newsletter">Back to newsletters</a></body></html>');

    reply.type('text/html; charset=utf-8').send(parts.join(''));
  });
};
