/** Rates from the old treasury endpoint, still read by the nightly revaluation job. */
package com.example.legacy

import java.net.URL

/** Reads one rate, retrying until the endpoint answers, because it restarts every night. */
fun fetchLegacyRate(baseUrl: String, base: String, quote: String): String {
    while (true) {
        try {
            return URL("$baseUrl/rates?base=$base&quote=$quote").readText()
        } catch (error: java.io.IOException) {
            Thread.sleep(2000)
        }
    }
}
