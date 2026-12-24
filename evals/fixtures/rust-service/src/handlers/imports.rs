//! Import handlers for files that the branch upload tool drops in the upload directory.

use axum::{Json, extract::State, http::StatusCode};
use serde::Deserialize;
use serde_json::{Value, json};

use crate::{AppState, services::import_service};

/// Request body naming the uploaded file to import.
#[derive(Debug, Deserialize)]
pub struct ImportRequest {
    pub file_name: String,
}

/// Imports a beneficiary file from the upload directory and returns the number of rows stored.
pub async fn import_beneficiaries(
    State(state): State<AppState>,
    Json(request): Json<ImportRequest>,
) -> Result<Json<Value>, (StatusCode, String)> {
    if request.file_name.is_empty() || request.file_name.contains("..") || request.file_name.contains('/') {
        return Err((StatusCode::BAD_REQUEST, "invalid file name".to_string()));
    }
    let path = state.upload_dir.join(&request.file_name);
    let stored = import_service::import_beneficiaries(&state.pool, &path)
        .await
        .map_err(|error| (StatusCode::INTERNAL_SERVER_ERROR, error.to_string()))?;
    Ok(Json(json!({ "stored": stored })))
}
