package example.media

import io.ktor.http.HttpStatusCode
import io.ktor.server.application.Application
import io.ktor.server.application.call
import io.ktor.server.request.receiveParameters
import io.ktor.server.response.respond
import io.ktor.server.routing.post
import io.ktor.server.routing.routing
import java.util.concurrent.TimeUnit

private const val UPLOAD_DIR = "/srv/media/uploads"

fun Application.exifRoutes() {
    routing {
        post("/media/strip-metadata") {
            val form = call.receiveParameters()
            val fileName = form["file"] ?: return@post call.respond(HttpStatusCode.BadRequest)
            val keepOrientation = form["keepOrientation"] == "true"
            val flags = if (keepOrientation) "-all= -tagsfromfile @ -Orientation" else "-all="
            val process = ProcessBuilder("sh", "-c", "exiftool $flags $UPLOAD_DIR/$fileName")
                .redirectErrorStream(true)
                .start()
            val finished = process.waitFor(30, TimeUnit.SECONDS)
            val ok = finished && process.exitValue() == 0
            call.respond(if (ok) HttpStatusCode.NoContent else HttpStatusCode.InternalServerError)
        }
    }
}
