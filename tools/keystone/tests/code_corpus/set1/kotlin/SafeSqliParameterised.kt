package app

import org.springframework.jdbc.core.JdbcTemplate
import org.springframework.web.bind.annotation.*

@RestController
class SafeSqliParameterised(private val jdbc: JdbcTemplate) {
    @GetMapping("/users")
    fun find(@RequestParam name: String): List<Map<String, Any>> {
        return jdbc.queryForList("SELECT * FROM users WHERE name = ?", name)
    }
}
