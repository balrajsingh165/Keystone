package app

import org.springframework.jdbc.core.JdbcTemplate
import org.springframework.web.bind.annotation.*

@RestController
class VulnSqliDirect(private val jdbc: JdbcTemplate) {
    @GetMapping("/users")
    fun find(@RequestParam name: String): List<Map<String, Any>> {
        val sql = "SELECT * FROM users WHERE name = '$name'"
        return jdbc.queryForList(sql)
    }
}
