package internal.sessions.sync

import io.ktor.http.*
import io.ktor.server.application.*
import io.ktor.server.request.*
import io.ktor.server.response.*
import io.ktor.server.routing.*
import kotlinx.serialization.Serializable
import kotlinx.serialization.SerializationException
import kotlinx.serialization.json.Json
import java.util.zip.GZIPInputStream

@Serializable
data class SessionDigest(val sessionId: String, val userId: Long, val expiresAt: Long)

@Serializable
data class DigestBatch(val sessions: List<SessionDigest>)

fun Route.digestSyncRoutes(cache: SessionCache) {
    put("/sync/digests/{node}") {
        val node = call.parameters["node"] ?: return@put call.respond(HttpStatusCode.BadRequest)
        val text = GZIPInputStream(call.receiveStream()).bufferedReader().use { it.readText() }
        val batch = try {
            Json.decodeFromString<DigestBatch>(text)
        } catch (e: SerializationException) {
            return@put call.respond(HttpStatusCode.UnprocessableEntity, "malformed digest batch")
        }
        cache.mergeDigests(node, batch.sessions)
        call.respond(HttpStatusCode.Accepted, mapOf("node" to node, "sessions" to batch.sessions.size))
    }
}
