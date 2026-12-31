package app

import io.ktor.server.application.*
import io.ktor.server.response.*
import io.ktor.server.routing.*
import java.io.File

fun Route.files(uploadDir: File) {
    get("/files/{name}") {
        val name = call.parameters["name"]!!
        val file = File(
            uploadDir,
            name
        )
        call.respondFile(file)
    }
}
