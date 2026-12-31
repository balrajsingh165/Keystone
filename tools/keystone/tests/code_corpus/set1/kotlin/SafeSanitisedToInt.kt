package app

import javax.servlet.http.HttpServletRequest
import org.springframework.jdbc.core.JdbcTemplate
import org.springframework.web.bind.annotation.*

@RestController
class SafeSanitisedToInt(private val jdbc: JdbcTemplate) {
    @GetMapping("/items")
    fun items(request: HttpServletRequest): List<Map<String, Any>> {
        val page = request.getParameter("page").toInt()
        val sql = "SELECT * FROM items ORDER BY id LIMIT 20 OFFSET ${page * 20}"
        return jdbc.queryForList(sql)
    }
}
