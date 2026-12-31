import { BadRequestException, Controller, Get, Query } from '@nestjs/common';

const RATES_URL = 'https://rates.pricing.internal/v1/latest';

@Controller('rates')
export class RatesController {
  @Get('convert')
  async convert(@Query('currency') currency: string, @Query('amount') amount: string) {
    const response = await fetch(RATES_URL, { headers: { accept: 'application/json' } });
    const table: Record<string, number> = await response.json();
    const code = String(currency || 'EUR').toUpperCase();
    if (!Object.prototype.hasOwnProperty.call(table, code)) {
      throw new BadRequestException('unknown currency');
    }
    return { currency: code, converted: Number(amount) * table[code] };
  }
}
