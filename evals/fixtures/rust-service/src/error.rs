//! The service's typed error. Handlers that return AppError get one consistent mapping to
//! HTTP status codes and error bodies.

use axum::{
    Json,
    http::StatusCode,
    response::{IntoResponse, Response},
};
use serde_json::json;

use crate::http_client::HttpError;

/// Errors a request can end in.
#[derive(Debug, thiserror::Error)]
pub enum AppError {
    /// The caller sent input that failed validation.
    #[error("invalid input: {0}")]
    InvalidInput(String),
    /// The requested resource does not exist; the code is returned to the caller.
    #[error("not found: {0}")]
    NotFound(&'static str),
    /// An upstream system failed after the shared client's retries.
    #[error("upstream failure: {0}")]
    Upstream(#[from] HttpError),
    /// The database failed.
    #[error("database failure: {0}")]
    Database(#[from] sqlx::Error),
    /// Any other failure reported by a lower layer.
    #[error("internal failure: {0}")]
    Internal(#[from] anyhow::Error),
}

impl IntoResponse for AppError {
    fn into_response(self) -> Response {
        let (status, code) = match &self {
            AppError::InvalidInput(_) => (StatusCode::BAD_REQUEST, "INVALID_INPUT"),
            AppError::NotFound(code) => (StatusCode::NOT_FOUND, *code),
            AppError::Upstream(_) => (StatusCode::BAD_GATEWAY, "UPSTREAM_UNAVAILABLE"),
            AppError::Database(_) | AppError::Internal(_) => (StatusCode::INTERNAL_SERVER_ERROR, "INTERNAL"),
        };
        if status.is_server_error() {
            tracing::error!(error = %self, "request failed");
        }
        (status, Json(json!({ "error": code }))).into_response()
    }
}
