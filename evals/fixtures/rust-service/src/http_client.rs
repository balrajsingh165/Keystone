//! Shared outbound HTTP client. Every call to another system goes through it so that it has
//! a timeout and a bounded number of retries.

use std::time::Duration;

use serde::de::DeserializeOwned;

/// Errors from an outbound call.
#[derive(Debug, thiserror::Error)]
pub enum HttpError {
    /// The client was built with unusable limits.
    #[error("invalid client configuration: {0}")]
    Config(&'static str),
    /// The upstream answered with an error status.
    #[error("upstream returned status {0}")]
    Status(u16),
    /// The request could not be sent, timed out or the body could not be decoded.
    #[error("upstream request failed: {0}")]
    Transport(#[from] reqwest::Error),
}

/// Timeout and retry limits for one upstream dependency.
#[derive(Debug, Clone, Copy)]
pub struct HttpClientConfig {
    pub timeout: Duration,
    pub max_attempts: u32,
    pub backoff: Duration,
}

/// A reqwest client with the limits from HttpClientConfig applied to every request.
#[derive(Debug, Clone)]
pub struct HttpClient {
    inner: reqwest::Client,
    config: HttpClientConfig,
}

impl HttpClient {
    /// Builds the client; rejects a configuration without a timeout or with more than five attempts.
    pub fn new(config: HttpClientConfig) -> Result<Self, HttpError> {
        if config.timeout.is_zero() || config.max_attempts == 0 || config.max_attempts > 5 {
            return Err(HttpError::Config("timeout must be set and attempts between 1 and 5"));
        }
        let inner = reqwest::Client::builder()
            .timeout(config.timeout)
            .connect_timeout(config.timeout)
            .build()?;
        Ok(Self { inner, config })
    }

    /// Sends a GET and decodes the JSON reply, retrying transport errors and 5xx replies.
    pub async fn get_json<T: DeserializeOwned>(&self, url: &str) -> Result<T, HttpError> {
        let mut last_error = HttpError::Config("no attempt made");
        for attempt in 1..=self.config.max_attempts {
            match self.inner.get(url).send().await {
                Ok(response) if response.status().is_server_error() => {
                    last_error = HttpError::Status(response.status().as_u16());
                }
                Ok(response) if !response.status().is_success() => {
                    return Err(HttpError::Status(response.status().as_u16()));
                }
                Ok(response) => return Ok(response.json::<T>().await?),
                Err(error) => last_error = HttpError::Transport(error),
            }
            if attempt < self.config.max_attempts {
                tokio::time::sleep(self.config.backoff).await;
            }
        }
        Err(last_error)
    }
}
