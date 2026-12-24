// Demonstrates: RUST-004, CORE-023, CORE-028
// File: src/kyc/client.rs
//! Client for the KYC system; every call goes through the shared HTTP client with a deadline.

use std::time::Duration;

use serde::Deserialize;
use crate::platform::http::{HttpClient, HttpError};

/// Most attempts for one status check, so a slow KYC system can never cause an endless retry.
const MAX_ATTEMPTS: u32 = 3;
/// Deadline for a single attempt, passed to the shared client on every call.
const ATTEMPT_TIMEOUT: Duration = Duration::from_secs(2);
/// Pause before each retry, so a struggling KYC system is not hammered.
const RETRY_PAUSE: Duration = Duration::from_millis(200);

/// The KYC system's answer, limited to the fields this service needs.
#[derive(Debug, Deserialize, PartialEq, Eq)]
pub(crate) struct KycStatus {
    pub(crate) status: KycState,
}

/// The states the KYC system may report; any other value fails deserialisation.
#[derive(Debug, Deserialize, PartialEq, Eq, Clone, Copy)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub(crate) enum KycState {
    Verified,
    Pending,
    Rejected,
}

/// Errors a status check returns to its caller.
#[derive(Debug, thiserror::Error)]
pub(crate) enum KycError {
    #[error("customer reference is empty")]
    EmptyCustomerRef,
    #[error("KYC system rejected the request")]
    Rejected(#[source] HttpError),
    #[error("KYC system unavailable after every attempt")]
    Unavailable(#[source] Option<HttpError>),
}

/// Asks the KYC system for a customer's status before a high-value change is allowed.
pub(crate) struct KycClient {
    http: HttpClient,
}

impl KycClient {
    /// Wraps the shared client, which already carries TLS, tracing and connection limits.
    pub(crate) fn new(http: HttpClient) -> Self {
        Self { http }
    }

    /// Returns the status, retrying only transient failures, at most `MAX_ATTEMPTS` times.
    pub(crate) async fn fetch_status(&self, customer_ref: &str) -> Result<KycStatus, KycError> {
        if customer_ref.trim().is_empty() {
            return Err(KycError::EmptyCustomerRef);
        }
        let mut last_error = None;
        for attempt in 1..=MAX_ATTEMPTS {
            if attempt > 1 {
                tokio::time::sleep(RETRY_PAUSE).await;
            }
            let outcome = self
                .http
                .get_json::<KycStatus>(&["v1", "kyc", customer_ref], ATTEMPT_TIMEOUT)
                .await;
            match outcome {
                Ok(status) => return Ok(status),
                Err(error) if error.is_transient() => {
                    tracing::warn!(%customer_ref, attempt, %error, "kyc call failed");
                    last_error = Some(error);
                }
                Err(error) => return Err(KycError::Rejected(error)),
            }
        }
        Err(KycError::Unavailable(last_error))
    }
}
