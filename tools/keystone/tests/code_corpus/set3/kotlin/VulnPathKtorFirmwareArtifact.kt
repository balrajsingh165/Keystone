package internal.devices.firmware

import io.ktor.http.*
import io.ktor.server.application.*
import io.ktor.server.response.*
import io.ktor.server.routing.*
import java.io.File

private val firmwareRoot = File(System.getenv("FIRMWARE_ROOT") ?: "/srv/firmware")

fun Application.firmwareModule() {
    routing {
        get("/firmware/{channel}/download") {
            val channel = call.parameters["channel"] ?: "stable"
            val artifact = call.request.queryParameters["artifact"]
                ?: return@get call.respond(HttpStatusCode.BadRequest, "artifact is required")
            val image = File(File(firmwareRoot, channel), artifact)
            if (!image.isFile) {
                return@get call.respond(HttpStatusCode.NotFound)
            }
            call.response.header(HttpHeaders.ContentDisposition, "attachment; filename=\"${image.name}\"")
            call.respondFile(image)
        }
    }
}
