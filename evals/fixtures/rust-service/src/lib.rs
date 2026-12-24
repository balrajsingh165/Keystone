//! rust-service is an evaluation fixture for the Keystone rulebook: a small axum service
//! with customer, account and import features, layered handlers → services → repositories.
#![forbid(unsafe_code)]

use std::{path::PathBuf, sync::Arc};

use axum::{
    Router,
    routing::{get, post},
};
use sqlx::PgPool;

pub mod error;
pub mod http_client;
pub mod legacy_rates;
pub mod money;
pub mod products;
pub mod telemetry;

/// HTTP handlers: extract, validate, call a service and respond.
pub mod handlers {
    pub mod customers;
    pub mod imports;
}

/// Business rules between the handlers and the repositories.
pub mod services {
    pub mod customer_service;
    pub mod import_service;
}

/// PostgreSQL access with bound parameters.
pub mod repositories {
    pub mod account_repository;
    pub mod customer_repository;
}

use repositories::{account_repository::AccountRepository, customer_repository::CustomerRepository};
use services::customer_service::CustomerService;

/// Shared state handed to every handler.
#[derive(Clone)]
pub struct AppState {
    pub customers: Arc<CustomerService<CustomerRepository>>,
    pub accounts: Arc<AccountRepository>,
    pub pool: PgPool,
    pub upload_dir: PathBuf,
}

/// Builds the application router with every route of the service.
pub fn router(state: AppState) -> Router {
    Router::new()
        .route("/customers/{customer_ref}", get(handlers::customers::get_customer))
        .route("/customers", get(handlers::customers::list_by_city))
        .route("/imports/beneficiaries", post(handlers::imports::import_beneficiaries))
        .with_state(state)
}
