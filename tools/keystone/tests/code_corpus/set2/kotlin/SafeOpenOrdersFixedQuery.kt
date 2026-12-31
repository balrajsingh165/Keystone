package com.storefront.web

import org.springframework.http.MediaType
import org.springframework.http.ResponseEntity
import org.springframework.jdbc.core.JdbcTemplate
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.RequestParam
import org.springframework.web.bind.annotation.RestController

@RestController
class OpenOrdersController(private val jdbc: JdbcTemplate) {

    @GetMapping("/orders/open/count")
    fun openCount(@RequestParam(defaultValue = "json") format: String): ResponseEntity<String> {
        val count = jdbc.queryForObject(
            "SELECT COUNT(*) FROM orders WHERE status = 'open'",
            Long::class.java
        ) ?: 0L
        return if (format == "text") {
            ResponseEntity.ok().contentType(MediaType.TEXT_PLAIN).body("$count open orders")
        } else {
            ResponseEntity.ok().contentType(MediaType.APPLICATION_JSON).body("{\"open\": $count}")
        }
    }
}
