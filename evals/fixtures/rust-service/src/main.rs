//! Starts the rust-service HTTP server: reads settings, connects to the database and serves
//! the router built in the library crate.

use std::{path::PathBuf, sync::Arc, time::Duration};

use anyhow::Context;
use rust_service::{
    AppState,
    repositories::{account_repository::AccountRepository, customer_repository::CustomerRepository},
    services::customer_service::CustomerService,
};
use sqlx::postgres::PgPoolOptions;

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    rust_service::telemetry::init().map_err(|error| anyhow::anyhow!(error))?;
    let database_url = std::env::var("DATABASE_URL").context("DATABASE_URL is not set")?;
    let upload_dir = std::env::var("UPLOAD_DIR").context("UPLOAD_DIR is not set")?;
    let pool = PgPoolOptions::new()
        .max_connections(10)
        .acquire_timeout(Duration::from_secs(5))
        .connect(&database_url)
        .await
        .context("connect to database")?;
    let state = AppState {
        customers: Arc::new(CustomerService::new(CustomerRepository::new(pool.clone()))),
        accounts: Arc::new(AccountRepository::new(pool.clone())),
        pool,
        upload_dir: PathBuf::from(upload_dir),
    };
    let listener = tokio::net::TcpListener::bind("0.0.0.0:8080").await.context("bind port 8080")?;
    tracing::info!(port = 8080, "rust-service listening");
    axum::serve(listener, rust_service::router(state)).await.context("serve")
}
