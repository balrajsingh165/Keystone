fun blocking() {
    // ruleid: kotlin-007-no-run-blocking
    runBlocking { work() }
}

fun main() {
    // ok: kotlin-007-no-run-blocking
    runBlocking { start() }
}
