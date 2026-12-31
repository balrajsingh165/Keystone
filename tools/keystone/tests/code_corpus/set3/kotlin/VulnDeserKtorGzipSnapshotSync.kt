package internal.sessions.sync

import io.ktor.http.*
import io.ktor.server.application.*
import io.ktor.server.request.*
import io.ktor.server.response.*
import io.ktor.server.routing.*
import java.io.ObjectInputStream
import java.util.zip.GZIPInputStream

fun Route.snapshotSyncRoutes(cache: SessionCache) {
    put("/sync/sessions/{node}") {
        val node = call.parameters["node"] ?: return@put call.respond(HttpStatusCode.BadRequest)
        val snapshot = ObjectInputStream(GZIPInputStream(call.receiveStream())).use { stream ->
            stream.readObject() as SessionSnapshot
        }
        cache.merge(node, snapshot)
        call.respond(HttpStatusCode.Accepted, mapOf("node" to node, "sessions" to snapshot.size))
    }
}
