fun money() {
    // ruleid: kotlin-004-no-float-money
    val totalAmount: Double = 10.5
    // ok: kotlin-004-no-float-money
    val totalAmount2: BigDecimal = BigDecimal("10.50")
    // ok: kotlin-004-no-float-money
    val ratio: Double = 0.5
}
