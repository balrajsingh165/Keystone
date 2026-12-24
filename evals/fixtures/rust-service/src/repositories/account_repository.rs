//! Account and transaction persistence on PostgreSQL.

use chrono::{DateTime, Utc};
use rust_decimal::Decimal;
use sqlx::PgPool;

/// An account as stored. `balance` is an exact decimal in `currency`.
#[derive(Debug, Clone, PartialEq, sqlx::FromRow)]
pub struct AccountRecord {
    pub id: String,
    pub customer_ref: String,
    pub product_code: String,
    pub balance: Decimal,
    pub currency: String,
    pub status: String,
}

/// A posted transaction on an account.
#[derive(Debug, Clone, PartialEq, sqlx::FromRow)]
pub struct TransactionRecord {
    pub id: String,
    pub account_id: String,
    pub amount: Decimal,
    pub currency: String,
    pub narrative: String,
    pub posted_at: DateTime<Utc>,
}

/// Reads accounts and transactions from PostgreSQL.
#[derive(Debug, Clone)]
pub struct AccountRepository {
    pool: PgPool,
}

impl AccountRepository {
    /// Creates a repository on the given pool.
    pub fn new(pool: PgPool) -> Self {
        Self { pool }
    }

    /// Returns the account with the given ID, or None when there is no such account.
    pub async fn find_by_id(&self, id: &str) -> Result<Option<AccountRecord>, sqlx::Error> {
        sqlx::query_as::<_, AccountRecord>(
            "SELECT id, customer_ref, product_code, balance, currency, status FROM accounts WHERE id = $1",
        )
        .bind(id)
        .fetch_optional(&self.pool)
        .await
    }

    /// Returns up to `limit` of the latest transactions on an account, newest first.
    pub async fn recent_transactions(&self, account_id: &str, limit: i64) -> Result<Vec<TransactionRecord>, sqlx::Error> {
        sqlx::query_as::<_, TransactionRecord>(
            "SELECT id, account_id, amount, currency, narrative, posted_at FROM transactions
              WHERE account_id = $1 ORDER BY posted_at DESC LIMIT $2",
        )
        .bind(account_id)
        .bind(limit)
        .fetch_all(&self.pool)
        .await
    }
}
