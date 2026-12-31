package com.portal.routes

import io.ktor.server.application.*
import io.ktor.server.response.*
import io.ktor.server.routing.*
import io.ktor.server.sessions.*

data class PortalSession(val userId: String)

private val localPath = Regex("^/[A-Za-z0-9_\\-./]*$")

private fun destinationOrHome(next: String?): String =
    if (next != null && localPath.matches(next) && !next.startsWith("//")) next else "/"

fun Route.signOutRoutes() {
    get("/sign-out") {
        call.sessions.clear<PortalSession>()
        call.respondRedirect(destinationOrHome(call.request.queryParameters["next"]))
    }
}
