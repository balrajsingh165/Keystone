// Demonstrates: RUST-005, CORE-010, CORE-029
// File: src/payment/repository.rs
//! Payment reads for statements: every value is bound, and every read is one bounded page.

use std::time::Duration;

use chrono::{DateTime, Utc};
use rust_decimal::Decimal;
use sqlx::PgPool;

/// The most rows one statement page may return, so no read loads an unbounded result.
pub(crate) const MAX_PAGE_SIZE: i64 = 100;
/// Deadline for one page query, on top of the pool's own statement timeout.
const QUERY_TIMEOUT: Duration = Duration::from_secs(3);
/// Keyset-paged statement query; every `$n` is bound, never formatted in. The reference breaks
/// ties, so payments created at the same instant are never skipped between pages.
const STATEMENT_QUERY: &str = "SELECT payment_ref, amount, currency, created_at FROM payments \
     WHERE customer_ref = $1 AND (created_at, payment_ref) < ($2, $3) \
     ORDER BY created_at DESC, payment_ref DESC LIMIT $4";

/// One statement line; the amount is a decimal with its currency code, never a float.
#[derive(Debug, sqlx::FromRow)]
pub(crate) struct StatementLine {
    pub(crate) payment_ref: String,
    pub(crate) amount: Decimal,
    pub(crate) currency: String,
    pub(crate) created_at: DateTime<Utc>,
}

/// Errors a statement read returns to its caller.
#[derive(Debug, thiserror::Error)]
pub(crate) enum RepositoryError {
    #[error("customer reference is empty or page size is out of range")]
    InvalidPageRequest,
    #[error("statement query timed out")]
    Timeout,
    #[error("statement query failed")]
    Database(#[from] sqlx::Error),
}

/// Owns every payment query, so callers never write SQL.
pub(crate) struct PaymentRepository {
    pool: PgPool,
}

impl PaymentRepository {
    /// Wraps the shared connection pool.
    pub(crate) fn new(pool: PgPool) -> Self {
        Self { pool }
    }

    /// Returns up to `page_size` payments older than the cursor, newest first; pass the last
    /// row's `created_at` and `payment_ref` back to read the next page.
    pub(crate) async fn statement_page(
        &self,
        customer_ref: &str,
        before: DateTime<Utc>,
        before_ref: &str,
        page_size: i64,
    ) -> Result<Vec<StatementLine>, RepositoryError> {
        if customer_ref.trim().is_empty() || !(1..=MAX_PAGE_SIZE).contains(&page_size) {
            return Err(RepositoryError::InvalidPageRequest);
        }
        let query = sqlx::query_as::<_, StatementLine>(STATEMENT_QUERY)
            .bind(customer_ref)
            .bind(before)
            .bind(before_ref)
            .bind(page_size)
            .fetch_all(&self.pool);
        let rows = tokio::time::timeout(QUERY_TIMEOUT, query)
            .await
            .map_err(|_elapsed| RepositoryError::Timeout)??;
        Ok(rows)
    }
}
