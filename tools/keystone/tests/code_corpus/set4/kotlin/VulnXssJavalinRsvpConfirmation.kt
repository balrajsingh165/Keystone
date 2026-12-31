package example.events

import io.javalin.Javalin
import io.javalin.http.Context

object RsvpPages {
    fun confirmation(ctx: Context) {
        val guest = ctx.queryParam("guest") ?: "friend"
        val eventId = ctx.pathParam("eventId").toLongOrNull() ?: 0L
        val plusOne = ctx.queryParam("plusOne") == "yes"
        ctx.html(
            """
            <html><body>
              <h1>See you there, $guest!</h1>
              <p>Your place at event #$eventId is reserved${if (plusOne) " (with a guest)" else ""}.</p>
            </body></html>
            """.trimIndent()
        )
    }
}

fun main() {
    val app = Javalin.create().start(7070)
    app.get("/events/{eventId}/rsvp/confirmed", RsvpPages::confirmation)
}
