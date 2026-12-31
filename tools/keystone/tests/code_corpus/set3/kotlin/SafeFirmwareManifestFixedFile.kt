package internal.devices.firmware

import io.ktor.http.*
import io.ktor.server.application.*
import io.ktor.server.response.*
import io.ktor.server.routing.*
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import java.io.File

private val manifestFile = File("/srv/firmware/manifest.json")

fun Application.firmwareManifestModule() {
    routing {
        get("/firmware/manifest") {
            val channel = call.request.queryParameters["channel"] ?: "stable"
            val hardware = call.request.queryParameters["hw"]
            val manifest = Json.parseToJsonElement(manifestFile.readText()).jsonObject
            val builds = manifest.getValue("builds").jsonArray
                .map { it.jsonObject }
                .filter { it["channel"]?.jsonPrimitive?.content == channel }
                .filter { hardware == null || it["hardware"]?.jsonPrimitive?.content == hardware }
            call.respondText(JsonArray(builds).toString(), ContentType.Application.Json)
        }
    }
}
