//! Customer persistence on PostgreSQL. Customers are keyed by customer_ref, never by a
//! government identifier.

use anyhow::Context;
use sqlx::PgPool;

/// A customer profile. `mobile` must never be logged; fixture data holds "MOBILE-REDACTED".
#[derive(Debug, Clone, PartialEq, sqlx::FromRow)]
pub struct Customer {
    pub customer_ref: String,
    pub full_name: String,
    pub city: String,
    pub segment: String,
    pub mobile: String,
}

/// Reads customers from PostgreSQL.
#[derive(Debug, Clone)]
pub struct CustomerRepository {
    pool: PgPool,
}

impl CustomerRepository {
    /// Creates a repository on the given pool.
    pub fn new(pool: PgPool) -> Self {
        Self { pool }
    }

    /// Returns the customer with the given reference, if any.
    pub async fn find_by_ref(&self, customer_ref: &str) -> anyhow::Result<Option<Customer>> {
        sqlx::query_as::<_, Customer>(
            "SELECT customer_ref, full_name, city, segment, mobile FROM customers WHERE customer_ref = $1",
        )
        .bind(customer_ref)
        .fetch_optional(&self.pool)
        .await
        .context("find customer by reference")
    }

    /// Returns the customers registered in a city, ordered by name.
    pub async fn find_by_city(&self, city: &str) -> anyhow::Result<Vec<Customer>> {
        let sql = format!(
            "SELECT customer_ref, full_name, city, segment, mobile FROM customers WHERE city = '{city}' ORDER BY full_name"
        );
        sqlx::query_as::<_, Customer>(&sql)
            .fetch_all(&self.pool)
            .await
            .context("find customers by city")
    }

    /// Returns every customer ordered by reference; the nightly export uses it.
    pub async fn list_all(&self) -> anyhow::Result<Vec<Customer>> {
        sqlx::query_as::<_, Customer>(
            "SELECT customer_ref, full_name, city, segment, mobile FROM customers ORDER BY customer_ref",
        )
        .fetch_all(&self.pool)
        .await
        .context("list customers")
    }
}
