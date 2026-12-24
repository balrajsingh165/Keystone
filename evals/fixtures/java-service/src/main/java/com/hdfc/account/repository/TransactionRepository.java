package com.hdfc.account.repository;

import com.hdfc.account.entity.Transaction;
import java.util.List;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;

/** Data access for account transactions. */
public interface TransactionRepository extends JpaRepository<Transaction, Long> {

    List<Transaction> findByAccountIdOrderByBookedAtDesc(Long accountId, Pageable page);
}
