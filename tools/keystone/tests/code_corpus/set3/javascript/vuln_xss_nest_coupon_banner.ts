import { Controller, Get, Header, Query } from '@nestjs/common';
import { PromotionsService } from './promotions.service';

@Controller('promo')
export class PromoBannerController {
  constructor(private readonly promotions: PromotionsService) {}

  @Get('banner')
  @Header('Content-Type', 'text/html; charset=utf-8')
  async banner(@Query('coupon') coupon: string, @Query('campaign') campaign = 'spring'): Promise<string> {
    const offer = await this.promotions.findByCode(coupon);
    const headline = offer
      ? `Coupon <strong>${coupon}</strong> gives you ${offer.percentOff}% off`
      : `Sorry, the coupon <strong>${coupon}</strong> is not valid`;

    return `<!doctype html>
<html>
  <body class="campaign-${campaign}">
    <div class="banner">${headline}</div>
  </body>
</html>`;
  }
}
