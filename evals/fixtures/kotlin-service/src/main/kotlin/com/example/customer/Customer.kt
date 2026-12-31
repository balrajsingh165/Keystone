/** Customer records as stored, and the view returned to callers. */
package com.example.customer

/** A customer as stored; mobile and PAN must never reach logs or responses. */
data class Customer(
    val id: String,
    val displayName: String,
    val city: String,
    val mobile: String,
    val pan: String,
)

/** The fields a caller may see. */
data class CustomerView(val id: String, val displayName: String, val city: String)
