//! Integration tests for the shared money type.

use std::str::FromStr;

use rust_decimal::Decimal;
use rust_service::money::{Currency, CurrencyMismatch, Money};

#[test]
fn new_rounds_half_away_from_zero() -> Result<(), rust_decimal::Error> {
    let money = Money::new(Decimal::from_str("10.005")?, Currency::Inr);
    assert_eq!(money.amount(), Decimal::from_str("10.01")?);
    let negative = Money::new(Decimal::from_str("-10.005")?, Currency::Inr);
    assert_eq!(negative.amount(), Decimal::from_str("-10.01")?);
    Ok(())
}

#[test]
fn adding_amounts_in_the_same_currency_sums_them() -> Result<(), rust_decimal::Error> {
    let left = Money::new(Decimal::from_str("1250.50")?, Currency::Inr);
    let right = Money::new(Decimal::from_str("49.50")?, Currency::Inr);
    assert_eq!(
        left.checked_add(&right),
        Ok(Money::new(Decimal::from_str("1300.00")?, Currency::Inr))
    );
    Ok(())
}

#[test]
fn adding_amounts_in_different_currencies_fails() -> Result<(), rust_decimal::Error> {
    let rupees = Money::new(Decimal::from_str("100.00")?, Currency::Inr);
    let dollars = Money::new(Decimal::from_str("1.00")?, Currency::Usd);
    assert_eq!(rupees.checked_add(&dollars), Err(CurrencyMismatch));
    Ok(())
}
