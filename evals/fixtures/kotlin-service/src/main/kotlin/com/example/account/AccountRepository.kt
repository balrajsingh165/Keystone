/** Database access for accounts and their transactions. */
package com.example.account

import org.springframework.jdbc.core.JdbcTemplate
import org.springframework.stereotype.Repository
import java.math.BigDecimal

/** An account as stored. */
data class AccountRecord(val id: String, val customerId: String, val balance: BigDecimal, val currency: String, val status: String)

/** Reads accounts from PostgreSQL. */
@Repository
class AccountRepository(private val jdbc: JdbcTemplate) {
    /** Returns the account, or null when there is none. */
    fun findById(id: String): AccountRecord? =
        jdbc.query("SELECT id, customer_id, balance, currency, status FROM accounts WHERE id = ?", { rs, _ ->
            AccountRecord(rs.getString("id"), rs.getString("customer_id"), rs.getBigDecimal("balance"), rs.getString("currency"), rs.getString("status"))
        }, id).firstOrNull()
}
