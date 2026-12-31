package example.lab

import io.ktor.http.HttpStatusCode
import io.ktor.server.application.Application
import io.ktor.server.application.call
import io.ktor.server.response.respond
import io.ktor.server.response.respondFile
import io.ktor.server.routing.get
import io.ktor.server.routing.routing
import java.nio.file.Files
import java.nio.file.Paths

private val REPORT_ROOT = Paths.get("/var/lib/labportal/reports").toAbsolutePath().normalize()

fun Application.labReportRoutes() {
    routing {
        get("/patients/{patientId}/reports") {
            val patientId = call.parameters["patientId"]?.toLongOrNull()
                ?: return@get call.respond(HttpStatusCode.BadRequest)
            val name = call.request.queryParameters["name"].orEmpty()
            val patientDir = REPORT_ROOT.resolve(patientId.toString())
            val resolved = patientDir.resolve(name).normalize()
            if (!resolved.startsWith(patientDir) || !Files.isRegularFile(resolved)) {
                return@get call.respond(HttpStatusCode.NotFound)
            }
            call.respondFile(resolved.toFile())
        }
    }
}
