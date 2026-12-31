import Router from '@koa/router';
import { execSync } from 'child_process';
import path from 'path';

const router = new Router({ prefix: '/media' });
const MEDIA_ROOT = '/srv/media';

interface TranscodeBody {
  assetId: number;
  resolution: string;
  codec?: string;
}

router.post('/transcode', async (ctx) => {
  const { assetId, resolution, codec = 'libx264' } = ctx.request.body as TranscodeBody;
  const input = path.join(MEDIA_ROOT, 'originals', `${Number(assetId)}.mp4`);
  const output = path.join(MEDIA_ROOT, 'renditions', `${Number(assetId)}_${Date.now()}.mp4`);

  const cmd = `ffmpeg -y -i ${input} -vf scale=${resolution} -c:v ${codec} ${output}`;
  execSync(cmd, { timeout: 120_000, stdio: 'ignore' });

  ctx.status = 201;
  ctx.body = { rendition: path.basename(output) };
});

export default router;
