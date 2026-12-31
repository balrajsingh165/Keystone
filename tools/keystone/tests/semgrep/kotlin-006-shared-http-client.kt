fun call(sharedClient: RatesClient) {
    // ruleid: kotlin-006-shared-http-client
    val body = URL("https://rates.example").readText()
    // ok: kotlin-006-shared-http-client
    val rates = sharedClient.get("/rates")
}
