// Demonstrates: RUST-010, CORE-007
// File: src/deposit/interest.rs
//! Simple interest on fixed deposits, tested beside the code, so every channel quotes one figure.

use rust_decimal::{Decimal, RoundingStrategy};

use crate::platform::money::Money;

/// Days in the interest year used by every deposit product.
const DAYS_IN_YEAR: Decimal = Decimal::from_parts(365, 0, 0, false, 0);

/// Reasons deposit terms cannot earn interest.
#[derive(Debug, PartialEq, Eq, thiserror::Error)]
pub(crate) enum InterestError {
    #[error("annual rate must be zero or more")]
    NegativeRate,
    #[error("term must be at least one day")]
    EmptyTerm,
    #[error("interest calculation overflowed")]
    Overflow,
}

/// Returns simple interest in the principal's currency, rounded half-even once, at the end.
pub(crate) fn simple_interest(
    principal: &Money,
    annual_rate_percent: Decimal,
    term_days: u32,
) -> Result<Money, InterestError> {
    if annual_rate_percent.is_sign_negative() {
        return Err(InterestError::NegativeRate);
    }
    if term_days == 0 {
        return Err(InterestError::EmptyTerm);
    }
    let interest = principal
        .amount()
        .checked_mul(annual_rate_percent)
        .and_then(|value| value.checked_mul(Decimal::from(term_days)))
        .and_then(|value| value.checked_div(Decimal::ONE_HUNDRED * DAYS_IN_YEAR))
        .ok_or(InterestError::Overflow)?;
    let rounding = RoundingStrategy::MidpointNearestEven;
    let rounded = interest.round_dp_with_strategy(principal.currency().minor_units(), rounding);
    Ok(Money::new(rounded, principal.currency()))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::platform::money::Currency;

    /// One lakh rupees, written in paise so the test never goes through a float.
    fn principal() -> Money {
        Money::new(Decimal::new(10_000_000, 2), Currency::Inr)
    }

    #[test]
    fn earns_interest_rounded_half_even_to_paise() -> Result<(), InterestError> {
        let interest = simple_interest(&principal(), Decimal::new(725, 2), 90)?;
        assert_eq!(interest.amount(), Decimal::new(178_767, 2));
        assert_eq!(interest.currency(), Currency::Inr);
        Ok(())
    }

    #[test]
    fn rejects_a_negative_rate() {
        let result = simple_interest(&principal(), Decimal::new(-1, 0), 90);
        assert_eq!(result.err(), Some(InterestError::NegativeRate));
    }

    #[test]
    fn rejects_a_zero_day_term() {
        let result = simple_interest(&principal(), Decimal::new(725, 2), 0);
        assert_eq!(result.err(), Some(InterestError::EmptyTerm));
    }
}
