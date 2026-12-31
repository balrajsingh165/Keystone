import Router from '@koa/router';
import { execFile } from 'child_process';
import { promisify } from 'util';
import path from 'path';

const run = promisify(execFile);
const router = new Router({ prefix: '/media' });
const MEDIA_ROOT = '/srv/media';
const PRESETS: ReadonlyMap<string, string[]> = new Map([
  ['mobile', ['-vf', 'scale=640:360', '-c:v', 'libx264']],
  ['hd', ['-vf', 'scale=1280:720', '-c:v', 'libx264']],
  ['archive', ['-vf', 'scale=1920:1080', '-c:v', 'libx265']],
]);

router.post('/renditions', async (ctx) => {
  const assetId = Number.parseInt(String(ctx.request.body?.assetId), 10);
  const presetArgs = PRESETS.get(String(ctx.request.body?.preset));
  if (!Number.isSafeInteger(assetId) || assetId <= 0 || !presetArgs) {
    ctx.throw(400, 'unknown asset or preset');
    return;
  }
  const input = path.join(MEDIA_ROOT, 'originals', `${assetId}.mp4`);
  const output = path.join(MEDIA_ROOT, 'renditions', `${assetId}_${Date.now()}.mp4`);
  await run('ffmpeg', ['-y', '-i', input, ...presetArgs, output], { timeout: 120_000 });
  ctx.status = 201;
  ctx.body = { rendition: path.basename(output) };
});

export default router;
