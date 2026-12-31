package com.notebook.routes

import io.ktor.http.*
import io.ktor.server.application.*
import io.ktor.server.request.*
import io.ktor.server.response.*
import io.ktor.server.routing.*
import java.io.File

private val notesDir = File("/var/lib/notebook/notes")

fun Route.noteRoutes() {
    put("/notes") {
        val name = call.request.queryParameters["name"]
            ?: return@put call.respond(HttpStatusCode.BadRequest)
        val body = call.receiveText()
        val target = File(notesDir, name)
        target.parentFile.mkdirs()
        target.writeText(body)
        call.respond(HttpStatusCode.Created, mapOf("saved" to target.name))
    }
}
