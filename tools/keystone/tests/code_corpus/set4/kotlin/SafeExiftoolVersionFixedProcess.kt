package example.media

import io.ktor.http.ContentType
import io.ktor.server.application.Application
import io.ktor.server.application.call
import io.ktor.server.response.respond
import io.ktor.server.response.respondText
import io.ktor.server.routing.get
import io.ktor.server.routing.routing

fun Application.toolingRoutes() {
    routing {
        get("/internal/tooling/exiftool") {
            val process = ProcessBuilder("exiftool", "-ver").redirectErrorStream(true).start()
            val version = process.inputStream.bufferedReader().readText().trim()
            process.waitFor()
            when (call.request.queryParameters["format"]) {
                "json" -> call.respond(mapOf("tool" to "exiftool", "version" to version))
                else -> call.respondText("exiftool $version", ContentType.Text.Plain)
            }
        }
    }
}
