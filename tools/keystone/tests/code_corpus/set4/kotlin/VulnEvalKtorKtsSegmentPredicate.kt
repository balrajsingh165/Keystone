package example.audience

import io.ktor.server.application.Application
import io.ktor.server.application.call
import io.ktor.server.request.receiveText
import io.ktor.server.response.respond
import io.ktor.server.routing.post
import io.ktor.server.routing.routing
import javax.script.ScriptEngineManager
import javax.script.SimpleBindings

data class Subscriber(val id: Long, val country: String, val orders: Int)

fun Application.segmentPreview(subscribers: List<Subscriber>) {
    val engine = ScriptEngineManager().getEngineByExtension("kts")
    routing {
        post("/segments/preview") {
            val predicate = call.receiveText()
            val matching = subscribers.filter { s ->
                val bindings = SimpleBindings().apply {
                    put("country", s.country)
                    put("orders", s.orders)
                }
                engine.eval(predicate, bindings) == true
            }
            call.respond(mapOf("count" to matching.size, "sample" to matching.take(5).map { it.id }))
        }
    }
}
