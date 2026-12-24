// Package money provides the shared Amount type. It holds money as integer minor units
// with an explicit currency so arithmetic on balances is exact.
package money

import "errors"

// Currency is an ISO 4217 currency code.
type Currency string

// INR is the Indian rupee; its minor unit is the paisa.
const INR Currency = "INR"

// ErrCurrencyMismatch reports an operation on two amounts in different currencies.
var ErrCurrencyMismatch = errors.New("money: currency mismatch")

// ErrInvalidRatio reports a ratio whose denominator is zero or negative.
var ErrInvalidRatio = errors.New("money: denominator must be positive")

// Amount is a sum of money in integer minor units of one currency.
type Amount struct {
	MinorUnits int64
	Currency   Currency
}

// New returns an Amount of the given minor units in the given currency.
func New(minorUnits int64, currency Currency) Amount {
	return Amount{MinorUnits: minorUnits, Currency: currency}
}

// Add returns the sum of two amounts in the same currency.
func (a Amount) Add(b Amount) (Amount, error) {
	if a.Currency != b.Currency {
		return Amount{}, ErrCurrencyMismatch
	}
	return New(a.MinorUnits+b.MinorUnits, a.Currency), nil
}

// MulRatio multiplies the amount by numerator/denominator and rounds half away from zero.
// Rates are passed as basis points, for example MulRatio(350, 10000) for 3.5 percent.
func (a Amount) MulRatio(numerator, denominator int64) (Amount, error) {
	if denominator <= 0 {
		return Amount{}, ErrInvalidRatio
	}
	product := a.MinorUnits * numerator
	half := denominator / 2
	if product >= 0 {
		return New((product+half)/denominator, a.Currency), nil
	}
	return New((product-half)/denominator, a.Currency), nil
}
