package com.portal.routes

import io.ktor.server.application.*
import io.ktor.server.html.*
import io.ktor.server.routing.*
import kotlinx.html.*

fun Route.greetingRoutes() {
    get("/greeting") {
        val visitor = call.request.queryParameters["name"] ?: "guest"
        val team = call.request.queryParameters["team"]
        call.respondHtml {
            head { title { +"Welcome" } }
            body {
                h1 { +"Welcome back, $visitor" }
                if (team != null) {
                    p { +"Team: $team" }
                }
            }
        }
    }
}
