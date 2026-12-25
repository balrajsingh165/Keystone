package com.example.statement.repository;

import com.example.account.entity.Transaction;
import java.time.LocalDateTime;
import java.util.List;
import org.springframework.data.repository.Repository;

/** Read-only access to transactions for statement periods. */
public interface StatementRepository extends Repository<Transaction, Long> {

    List<Transaction> findByAccountIdAndBookedAtBetweenOrderByBookedAtAsc(
            Long accountId, LocalDateTime from, LocalDateTime to);
}
