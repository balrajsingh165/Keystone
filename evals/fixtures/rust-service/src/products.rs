//! Loan products the bank offers, and the simple-interest helper used by the overdraft
//! screen.

/// A loan product and its published annual interest rate. The values are synthetic.
#[derive(Debug, Clone, PartialEq)]
pub struct LoanProduct {
    pub code: &'static str,
    pub name: &'static str,
    pub annual_rate_percent: f64,
    pub max_tenure_months: u32,
}

/// The loan products on sale.
pub static LOAN_PRODUCTS: [LoanProduct; 2] = [
    LoanProduct {
        code: "PL-STANDARD",
        name: "Personal Loan",
        annual_rate_percent: 10.5,
        max_tenure_months: 60,
    },
    LoanProduct {
        code: "HL-FLOATING",
        name: "Home Loan",
        annual_rate_percent: 8.75,
        max_tenure_months: 360,
    },
];

/// Returns the loan product with the given code, if it is on sale.
pub fn find_product(code: &str) -> Option<&'static LoanProduct> {
    LOAN_PRODUCTS.iter().find(|product| product.code == code)
}

/// Simple interest on an overdraft for a number of days, shown on the overdraft screen.
pub fn simple_interest(principal: f64, annual_rate_percent: f64, days: u32) -> f64 {
    principal * annual_rate_percent / 100.0 * f64::from(days) / 365.0
}
