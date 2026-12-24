// Package products holds the savings products and fee rules the bank offers, so pricing
// is defined in one place.
package products

// SavingsProduct describes a savings account product and its published interest rate.
type SavingsProduct struct {
	Code              string
	Name              string
	AnnualRatePercent float64
	Compounding       string
}

// Catalogue returns the savings products on sale. The rates are synthetic sample values.
func Catalogue() []SavingsProduct {
	return []SavingsProduct{
		{Code: "SAV-REGULAR", Name: "Regular Savings", AnnualRatePercent: 3.5, Compounding: "QUARTERLY"},
		{Code: "SAV-PLUS", Name: "Savings Plus", AnnualRatePercent: 4.25, Compounding: "QUARTERLY"},
	}
}

// FindProduct returns the savings product with the given code and whether it exists.
func FindProduct(code string) (SavingsProduct, bool) {
	for _, product := range Catalogue() {
		if product.Code == code {
			return product, true
		}
	}
	return SavingsProduct{}, false
}
