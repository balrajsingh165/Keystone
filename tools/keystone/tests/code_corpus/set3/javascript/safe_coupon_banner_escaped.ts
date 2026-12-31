import { Controller, Get, Header, Query } from '@nestjs/common';
import escapeHtml from 'escape-html';
import { PromotionsService } from './promotions.service';

@Controller('offers')
export class OfferBannerController {
  constructor(private readonly promotions: PromotionsService) {}

  @Get('banner')
  @Header('Content-Type', 'text/html; charset=utf-8')
  async banner(@Query('coupon') coupon = ''): Promise<string> {
    const offer = await this.promotions.findByCode(coupon);
    const shown = escapeHtml(String(coupon));
    const headline = offer
      ? `Coupon <strong>${shown}</strong> gives you ${Number(offer.percentOff)}% off`
      : `Sorry, the coupon <strong>${shown}</strong> is not valid`;

    return `<!doctype html>
<html>
  <body>
    <div class="banner">${headline}</div>
  </body>
</html>`;
  }
}
