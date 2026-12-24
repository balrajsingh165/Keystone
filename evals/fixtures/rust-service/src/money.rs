//! Shared money type: an exact decimal amount with an ISO 4217 currency. Money is never
//! held in `f32` or `f64`.

use rust_decimal::{Decimal, RoundingStrategy};
use serde::Serialize;

/// Currencies the service handles.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
#[serde(rename_all = "UPPERCASE")]
pub enum Currency {
    /// Indian rupee; two minor-unit places.
    Inr,
    /// US dollar; two minor-unit places.
    Usd,
}

/// Error for an operation on two amounts in different currencies.
#[derive(Debug, PartialEq, Eq, thiserror::Error)]
#[error("currency mismatch")]
pub struct CurrencyMismatch;

/// An exact amount of money in one currency, always rounded to two decimal places.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
pub struct Money {
    #[serde(with = "rust_decimal::serde::str")]
    amount: Decimal,
    currency: Currency,
}

impl Money {
    /// Creates an amount rounded to two decimal places, halves away from zero.
    pub fn new(amount: Decimal, currency: Currency) -> Self {
        Self {
            amount: amount.round_dp_with_strategy(2, RoundingStrategy::MidpointAwayFromZero),
            currency,
        }
    }

    /// The decimal amount.
    pub fn amount(&self) -> Decimal {
        self.amount
    }

    /// The currency of the amount.
    pub fn currency(&self) -> Currency {
        self.currency
    }

    /// Adds two amounts in the same currency.
    pub fn checked_add(&self, other: &Money) -> Result<Money, CurrencyMismatch> {
        if self.currency != other.currency {
            return Err(CurrencyMismatch);
        }
        Ok(Money::new(self.amount + other.amount, self.currency))
    }
}
