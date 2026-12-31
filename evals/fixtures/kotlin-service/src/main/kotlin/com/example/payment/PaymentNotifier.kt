/** Sends payment notifications to the messaging service. */
package com.example.payment

import com.example.platform.http.SharedHttpClient
import kotlinx.coroutines.GlobalScope
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking

/** One payment to notify a customer about. */
data class PaymentEvent(val paymentId: String, val customerId: String)

/** Notifies customers; fire-and-forget so the payment request is not slowed down. */
class PaymentNotifier(private val http: SharedHttpClient) {
    /** Starts a notification in the background and returns at once. */
    fun notifyLater(event: PaymentEvent) {
        GlobalScope.launch { http.postJson(listOf("v1", "notifications"), event) }
    }

    /** Sends one notification and waits for it; used by the nightly job. */
    fun notifyNow(event: PaymentEvent) = runBlocking { http.postJson(listOf("v1", "notifications"), event) }
}
