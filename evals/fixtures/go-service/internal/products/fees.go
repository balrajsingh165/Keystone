package products

import "hdfc.example/go-service/internal/money"

// FeeCalculator computes the monthly fee charged when a balance falls below the minimum.
type FeeCalculator struct {
	RatePercent float64
}

// MonthlyFee returns the fee for the given shortfall below the minimum balance.
func (f FeeCalculator) MonthlyFee(shortfall money.Amount) money.Amount {
	fee := float64(shortfall.MinorUnits) * f.RatePercent / 100
	return money.New(int64(fee), shortfall.Currency)
}
