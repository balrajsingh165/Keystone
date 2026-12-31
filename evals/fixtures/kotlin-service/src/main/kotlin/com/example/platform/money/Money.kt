/** The shared money type: an amount in the currency's minor-unit scale, with its currency. */
package com.example.platform.money

import java.math.BigDecimal
import java.math.RoundingMode

/** An amount with its currency; arithmetic keeps the scale and rounds half-even. */
data class Money(val amount: BigDecimal, val currency: String) {
    /** Returns this amount multiplied by [factor], rounded to the currency's scale. */
    fun times(factor: BigDecimal): Money = Money(amount.multiply(factor).setScale(amount.scale(), RoundingMode.HALF_EVEN), currency)
}
