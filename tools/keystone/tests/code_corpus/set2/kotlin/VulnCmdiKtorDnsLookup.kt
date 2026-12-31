package com.netops.routes

import io.ktor.server.application.*
import io.ktor.server.response.*
import io.ktor.server.routing.*
import java.util.concurrent.TimeUnit

fun Route.diagnosticsRoutes() {
    get("/diagnostics/dns") {
        val hostname = call.request.queryParameters["host"] ?: "localhost"
        val recordType = call.request.queryParameters["type"] ?: "A"
        val process = ProcessBuilder("sh", "-c", "dig +short $recordType $hostname")
            .redirectErrorStream(true)
            .start()
        process.waitFor(5, TimeUnit.SECONDS)
        call.respondText(process.inputStream.bufferedReader().readText())
    }
}
