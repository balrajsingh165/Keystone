package com.crm.routes

import io.ktor.server.application.*
import io.ktor.server.response.*
import io.ktor.server.routing.*
import javax.sql.DataSource

private const val SEARCH_SQL = "SELECT name FROM customers WHERE name LIKE ? ORDER BY name LIMIT 50"

fun Route.customerRoutes(dataSource: DataSource) {
    get("/customers/search") {
        val term = call.request.queryParameters["term"] ?: ""
        val names = mutableListOf<String>()
        dataSource.connection.use { conn ->
            conn.prepareStatement(SEARCH_SQL).use { stmt ->
                stmt.setString(1, "%$term%")
                stmt.executeQuery().use { rs ->
                    while (rs.next()) names.add(rs.getString("name"))
                }
            }
        }
        call.respond(mapOf("results" to names))
    }
}
