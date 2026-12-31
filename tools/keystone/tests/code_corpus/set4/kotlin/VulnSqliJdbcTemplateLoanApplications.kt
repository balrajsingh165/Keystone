package example.lending

import org.springframework.jdbc.core.JdbcTemplate
import org.springframework.stereotype.Repository
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.RequestParam
import org.springframework.web.bind.annotation.RestController

@Repository
class LoanApplicationRepository(private val jdbc: JdbcTemplate) {
    fun findByStatus(status: String, sortColumn: String): List<Map<String, Any?>> =
        jdbc.queryForList(
            "SELECT id, applicant_ref, amount_cents, status FROM loan_applications " +
                "WHERE status = '$status' ORDER BY $sortColumn DESC LIMIT 100"
        )
}

@RestController
class LoanApplicationController(private val repository: LoanApplicationRepository) {

    @GetMapping("/backoffice/loans")
    fun list(
        @RequestParam(defaultValue = "SUBMITTED") status: String,
        @RequestParam(name = "sort", defaultValue = "created_at") sort: String,
    ): List<Map<String, Any?>> = repository.findByStatus(status, sort)
}
