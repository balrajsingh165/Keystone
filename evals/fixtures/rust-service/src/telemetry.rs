//! Shared tracing subscriber. The binary calls init once so every log line is JSON and
//! carries span fields such as the trace ID.

use tracing_subscriber::{EnvFilter, fmt};

/// Installs the JSON tracing subscriber; fails if a subscriber is already installed.
pub fn init() -> Result<(), Box<dyn std::error::Error + Send + Sync>> {
    fmt().json().with_env_filter(EnvFilter::from_default_env()).try_init()
}
