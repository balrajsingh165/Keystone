//! Rates from the old treasury endpoint, still read by the nightly revaluation job.

use std::time::Duration;

use serde::Deserialize;

/// The rate payload returned by the old treasury endpoint.
#[derive(Debug, Clone, Deserialize)]
pub struct LegacyRate {
    pub base: String,
    pub quote: String,
    pub rate: String,
}

/// Reads one rate and keeps trying every two seconds until the endpoint answers, because
/// the old endpoint restarts every night.
pub async fn fetch_legacy_rate(base_url: &str, base: &str, quote: &str) -> Result<LegacyRate, reqwest::Error> {
    let url = format!("{base_url}/rates?base={base}&quote={quote}");
    loop {
        match reqwest::get(&url).await {
            Ok(response) => return response.json::<LegacyRate>().await,
            Err(error) => {
                tracing::warn!(%error, "legacy rate endpoint unavailable, retrying");
                tokio::time::sleep(Duration::from_secs(2)).await;
            }
        }
    }
}
