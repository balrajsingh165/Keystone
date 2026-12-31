import express, { Request, Response } from 'express';

const app = express();
const BADGE_HOSTS = new Set(['badges.ci.internal', 'coverage.ci.internal']);

app.get('/proxy/badge', async (req: Request, res: Response) => {
  let target: URL;
  try {
    target = new URL(String(req.query.src));
  } catch {
    return res.status(400).send('src must be an absolute URL');
  }
  if (target.protocol !== 'https:' || !BADGE_HOSTS.has(target.hostname) || target.port !== '') {
    return res.status(403).send('badge host is not permitted');
  }
  const upstream = await fetch(target, { redirect: 'error' });
  res.status(upstream.status);
  res.type('image/svg+xml');
  res.send(Buffer.from(await upstream.arrayBuffer()));
});

export default app;
