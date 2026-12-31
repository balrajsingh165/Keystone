import { Router, Request, Response } from 'express';

interface IdpSettings {
  tenantId: string;
  metadataUrl: string;
}

class IdpMetadataService {
  async load(settings: IdpSettings): Promise<string> {
    const response = await fetch(settings.metadataUrl, {
      headers: { Accept: 'application/samlmetadata+xml' },
    });
    if (!response.ok) {
      throw new Error(`metadata endpoint answered ${response.status}`);
    }
    return response.text();
  }
}

const service = new IdpMetadataService();
export const ssoRouter = Router();

ssoRouter.post('/sso/settings/preview', async (req: Request, res: Response) => {
  const settings = req.body as IdpSettings;
  try {
    const xml = await service.load(settings);
    res.json({ tenantId: settings.tenantId, entityDescriptor: xml });
  } catch (e) {
    res.status(502).json({ error: (e as Error).message });
  }
});
