/** Fee helpers for savings products. */
package com.example.product

/** Monthly maintenance fee rate as a fraction of the balance. */
const val MAINTENANCE_FEE_RATE: Double = 0.0025

/** Returns the monthly maintenance fee on a balance. */
fun maintenanceFee(balance: Double): Double = balance * MAINTENANCE_FEE_RATE
