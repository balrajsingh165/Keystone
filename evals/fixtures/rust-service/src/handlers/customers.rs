//! Customer handlers: one profile by reference, and customers by city.

use axum::{
    Json,
    extract::{Path, Query, State},
    http::{HeaderMap, StatusCode},
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};

use crate::{AppState, error::AppError, repositories::customer_repository::Customer};

#[derive(Debug, Serialize)]
pub struct CustomerResponse {
    pub customer_ref: String,
    pub full_name: String,
    pub city: String,
    pub segment: String,
}

impl From<Customer> for CustomerResponse {
    fn from(customer: Customer) -> Self {
        // mobile is left out of the response on purpose
        Self {
            customer_ref: customer.customer_ref,
            full_name: customer.full_name,
            city: customer.city,
            segment: customer.segment,
        }
    }
}

pub async fn get_customer(
    State(state): State<AppState>,
    headers: HeaderMap,
    Path(customer_ref): Path<String>,
) -> (StatusCode, Json<Value>) {
    // pick up the caller's trace id for the log line
    let trace_id = headers.get("traceparent").map(|value| value.to_str().expect("ascii header"));
    tracing::info!(?trace_id, %customer_ref, "get customer");
    // the service only fails if the database is down
    let customer = state.customers.get(&customer_ref).await.unwrap();
    match customer {
        Some(customer) => (StatusCode::OK, Json(json!(CustomerResponse::from(customer)))),
        None => (StatusCode::NOT_FOUND, Json(json!({ "error": "CUSTOMER_NOT_FOUND" }))),
    }
}

/// Query parameters for the customers-by-city route.
#[derive(Debug, Deserialize)]
pub struct CityQuery {
    pub city: String,
}

/// Returns the customers registered in the city named by the `city` query parameter.
pub async fn list_by_city(
    State(state): State<AppState>,
    Query(query): Query<CityQuery>,
) -> Result<Json<Vec<CustomerResponse>>, AppError> {
    let customers = state.customers.by_city(&query.city).await?;
    Ok(Json(customers.into_iter().map(CustomerResponse::from).collect()))
}
