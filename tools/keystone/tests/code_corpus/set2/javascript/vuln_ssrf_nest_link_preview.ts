import { Controller, Get, Injectable, Query } from '@nestjs/common';

@Injectable()
export class PreviewService {
  async fetchTitle(pageUrl: string): Promise<string | null> {
    const response = await fetch(pageUrl, { redirect: 'follow' });
    const html = await response.text();
    const match = html.match(/<title>([^<]*)<\/title>/i);
    return match ? match[1].trim() : null;
  }
}

@Controller('links')
export class LinkPreviewController {
  constructor(private readonly previews: PreviewService) {}

  @Get('preview')
  async preview(@Query('url') url: string) {
    const title = await this.previews.fetchTitle(url);
    return { url, title };
  }
}
