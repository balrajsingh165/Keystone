package com.portal.routes

import io.ktor.server.application.*
import io.ktor.server.response.*
import io.ktor.server.routing.*
import java.io.ByteArrayInputStream
import java.io.ObjectInputStream
import java.util.Base64

private fun decodePreferences(encoded: String): Any {
    val bytes = Base64.getDecoder().decode(encoded)
    return ObjectInputStream(ByteArrayInputStream(bytes)).use { it.readObject() }
}

fun Route.preferenceRoutes() {
    get("/preferences") {
        val cookie = call.request.cookies["prefs"]
        val prefs = if (cookie != null) decodePreferences(cookie) else emptyMap<String, String>()
        call.respond(mapOf("preferences" to prefs.toString()))
    }
}
