// Demonstrates: RUST-002, RUST-007, CORE-025
// File: src/address/handler.rs
//! HTTP handler for address changes: validate the body, delegate to the service, map the errors.

use std::sync::Arc;

use axum::extract::{Path, State};
use axum::http::StatusCode;
use axum::response::{IntoResponse, Response};
use axum::Json;
use serde::Deserialize;

use crate::address::service::{AddressService, AddressView, ServiceError};

/// The address body as typed by the customer; `validate` checks it before the service sees it.
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub(crate) struct UpdateAddressRequest {
    pub(crate) line1: String,
    pub(crate) line2: Option<String>,
    pub(crate) city: String,
    pub(crate) pin_code: String,
}

impl UpdateAddressRequest {
    /// Rejects empty or over-long fields and a PIN code that is not exactly six digits.
    pub(crate) fn validate(&self) -> Result<(), ApiError> {
        let line1_valid = !self.line1.trim().is_empty() && self.line1.len() <= 120;
        let line2_valid = self.line2.as_ref().is_none_or(|line| line.len() <= 120);
        let city_valid = !self.city.trim().is_empty() && self.city.len() <= 60;
        let pin_digits = self.pin_code.bytes().all(|byte| byte.is_ascii_digit());
        let pin_valid = self.pin_code.len() == 6 && pin_digits;
        if line1_valid && line2_valid && city_valid && pin_valid {
            Ok(())
        } else {
            Err(ApiError::InvalidRequest)
        }
    }
}

/// Every way this handler can fail; each maps to one status and a body with no internal detail.
#[derive(Debug, thiserror::Error)]
pub(crate) enum ApiError {
    /// The body failed validation.
    #[error("invalid address request")]
    InvalidRequest,
    /// The service refused or failed the change.
    #[error(transparent)]
    Service(#[from] ServiceError),
}

impl IntoResponse for ApiError {
    /// Logs the cause through `tracing` and returns only the status text, never the error detail.
    fn into_response(self) -> Response {
        let status = match &self {
            ApiError::InvalidRequest => StatusCode::BAD_REQUEST,
            ApiError::Service(ServiceError::CustomerNotFound) => StatusCode::NOT_FOUND,
            ApiError::Service(_) => StatusCode::INTERNAL_SERVER_ERROR,
        };
        tracing::warn!(error = %self, status = status.as_u16(), "address update failed");
        (status, status.canonical_reason().unwrap_or("Error")).into_response()
    }
}

/// Lets a customer correct their postal address without visiting a branch.
#[tracing::instrument(skip(service, request))]
pub(crate) async fn update_address(
    State(service): State<Arc<AddressService>>,
    Path(customer_ref): Path<String>,
    Json(request): Json<UpdateAddressRequest>,
) -> Result<Json<AddressView>, ApiError> {
    request.validate()?;
    let view = service.update_address(&customer_ref, &request).await?;
    tracing::info!(%customer_ref, "address updated");
    Ok(Json(view))
}
