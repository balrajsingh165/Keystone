package app

import java.net.URL

private const val BASE = "https://partner.example"

fun partnerHealth(): String {
    return URL("$BASE/health").readText()
}
