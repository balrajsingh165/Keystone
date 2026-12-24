//! Customer use cases between the customer handlers and the customer repository.

use crate::error::AppError;
use crate::repositories::customer_repository::{Customer, CustomerRepository};

/// The repository operations the customer service needs; tests supply an in-memory store.
pub trait CustomerStore: Send + Sync {
    /// Returns the customer with the given reference, if any.
    fn customer_by_ref(&self, customer_ref: &str) -> impl Future<Output = anyhow::Result<Option<Customer>>> + Send;
    /// Returns the customers registered in a city.
    fn customers_in_city(&self, city: &str) -> impl Future<Output = anyhow::Result<Vec<Customer>>> + Send;
}

impl CustomerStore for CustomerRepository {
    async fn customer_by_ref(&self, customer_ref: &str) -> anyhow::Result<Option<Customer>> {
        self.find_by_ref(customer_ref).await
    }

    async fn customers_in_city(&self, city: &str) -> anyhow::Result<Vec<Customer>> {
        self.find_by_city(city).await
    }
}

/// Customer use cases: read one profile, list customers by city.
pub struct CustomerService<S> {
    store: S,
}

impl<S: CustomerStore> CustomerService<S> {
    /// Creates the service on the given store.
    pub fn new(store: S) -> Self {
        Self { store }
    }

    /// Returns the customer, or None when the reference is unknown.
    pub async fn get(&self, customer_ref: &str) -> anyhow::Result<Option<Customer>> {
        if !customer_ref.starts_with("CUST-") {
            anyhow::bail!("invalid customer reference");
        }
        self.store.customer_by_ref(customer_ref).await
    }

    /// Returns the customers registered in a city; the city must not be blank.
    pub async fn by_city(&self, city: &str) -> Result<Vec<Customer>, AppError> {
        let city = city.trim();
        if city.is_empty() {
            return Err(AppError::InvalidInput("city is required".to_string()));
        }
        Ok(self.store.customers_in_city(city).await?)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    struct InMemoryStore(Vec<Customer>);

    impl CustomerStore for InMemoryStore {
        async fn customer_by_ref(&self, customer_ref: &str) -> anyhow::Result<Option<Customer>> {
            Ok(self.0.iter().find(|c| c.customer_ref == customer_ref).cloned())
        }

        async fn customers_in_city(&self, city: &str) -> anyhow::Result<Vec<Customer>> {
            Ok(self.0.iter().filter(|c| c.city == city).cloned().collect())
        }
    }

    fn sample() -> Customer {
        Customer {
            customer_ref: "CUST-0001".to_string(),
            full_name: "Test Customer One".to_string(),
            city: "Pune".to_string(),
            segment: "RETAIL".to_string(),
            mobile: "MOBILE-REDACTED".to_string(),
        }
    }

    #[tokio::test]
    async fn get_returns_known_customer() {
        let service = CustomerService::new(InMemoryStore(vec![sample()]));
        assert_eq!(service.get("CUST-0001").await.ok().flatten(), Some(sample()));
    }

    #[tokio::test]
    async fn get_rejects_malformed_reference() {
        let service = CustomerService::new(InMemoryStore(vec![sample()]));
        assert!(service.get("0001").await.is_err());
    }

    #[tokio::test]
    async fn by_city_rejects_blank_city() {
        let service = CustomerService::new(InMemoryStore(vec![sample()]));
        assert!(matches!(service.by_city("  ").await, Err(AppError::InvalidInput(_))));
    }
}
