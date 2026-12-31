package example.grants

import org.springframework.jdbc.core.namedparam.MapSqlParameterSource
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.RequestParam
import org.springframework.web.bind.annotation.RestController

@RestController
class GrantApplicationController(private val jdbc: NamedParameterJdbcTemplate) {

    @GetMapping("/backoffice/grants")
    fun list(@RequestParam stage: String, @RequestParam(defaultValue = "newest") sort: String): List<Map<String, Any?>> {
        val orderBy = when (sort) {
            "amount" -> "requested_cents DESC"
            "applicant" -> "applicant_name ASC"
            else -> "submitted_at DESC"
        }
        val params = MapSqlParameterSource().addValue("stage", stage)
        return jdbc.queryForList(
            "SELECT id, applicant_name, requested_cents FROM grant_applications WHERE stage = :stage ORDER BY $orderBy LIMIT 100",
            params,
        )
    }
}
