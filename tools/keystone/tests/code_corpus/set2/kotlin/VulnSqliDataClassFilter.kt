package com.freightline.web

import org.springframework.jdbc.core.JdbcTemplate
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.RequestParam
import org.springframework.web.bind.annotation.RestController

data class ShipmentFilter(val region: String, val carrier: String?)

@RestController
class ShipmentController(private val jdbc: JdbcTemplate) {

    @GetMapping("/shipments")
    fun list(
        @RequestParam region: String,
        @RequestParam(required = false) carrier: String?
    ): List<Map<String, Any>> {
        val filter = ShipmentFilter(region, carrier)
        var sql = "SELECT id, carrier, eta FROM shipments WHERE region = '${filter.region}'"
        if (filter.carrier != null) {
            sql += " AND carrier = '${filter.carrier}'"
        }
        return jdbc.queryForList(sql)
    }
}
