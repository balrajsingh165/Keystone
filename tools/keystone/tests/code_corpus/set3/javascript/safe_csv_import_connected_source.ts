import { Router, Request, Response } from 'express';
import { parse } from 'csv-parse/sync';

const router = Router();
const CONNECTED_SOURCES = new Set(['files.crm-partner.example', 'exports.mailing.internal']);

function resolveSource(raw: unknown): URL | null {
  try {
    const url = new URL(String(raw));
    const connected = url.protocol === 'https:' && CONNECTED_SOURCES.has(url.hostname) && url.port === '';
    return connected ? url : null;
  } catch {
    return null;
  }
}

router.post('/contacts/sync', async (req: Request, res: Response) => {
  const source = resolveSource(req.body.sourceUrl);
  if (!source) {
    return res.status(422).json({ error: 'sourceUrl must point to a connected data source' });
  }
  const upstream = await fetch(source, { redirect: 'error', signal: AbortSignal.timeout(10_000) });
  if (!upstream.ok) {
    return res.status(502).json({ error: 'source responded with an error' });
  }
  const rows = parse(await upstream.text(), { columns: true, skip_empty_lines: true });
  res.status(202).json({ listId: Number(req.body.listId), received: rows.length });
});

export default router;
