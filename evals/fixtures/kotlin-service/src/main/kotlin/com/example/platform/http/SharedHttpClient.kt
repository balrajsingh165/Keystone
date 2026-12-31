/** The shared outbound HTTP client: TLS, tracing, a deadline per call and bounded retries. */
package com.example.platform.http

import kotlin.time.Duration
import kotlin.time.Duration.Companion.seconds

/** A failed outbound call; transient failures may be retried. */
class HttpError(val reason: String, val isTransient: Boolean) : RuntimeException(reason)

/** Every outbound call in this service goes through this client. */
interface SharedHttpClient {
    /** Sends a GET and decodes the JSON body; fails with [HttpError] after [timeout]. */
    suspend fun <T> getJson(path: List<String>, type: Class<T>, timeout: Duration = DEFAULT_TIMEOUT): Result<T>

    /** Sends a POST with a JSON body; fails with [HttpError] after [timeout]. */
    suspend fun postJson(path: List<String>, body: Any, timeout: Duration = DEFAULT_TIMEOUT): Result<Unit>

    /** Defaults shared by every caller. */
    companion object {
        /** Deadline used when a caller does not pass one. */
        val DEFAULT_TIMEOUT = 2.seconds
    }
}
