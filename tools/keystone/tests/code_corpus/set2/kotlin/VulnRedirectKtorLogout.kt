package com.portal.routes

import io.ktor.server.application.*
import io.ktor.server.response.*
import io.ktor.server.routing.*
import io.ktor.server.sessions.*

data class UserSession(val userId: String)

fun Route.sessionRoutes() {
    get("/logout") {
        call.sessions.clear<UserSession>()
        val next = call.request.queryParameters["next"]
        val destination = if (next.isNullOrBlank()) "/" else next
        call.respondRedirect(destination)
    }
}
