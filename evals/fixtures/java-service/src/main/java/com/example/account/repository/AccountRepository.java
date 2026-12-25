package com.example.account.repository;

import com.example.account.entity.Account;
import java.util.Optional;
import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;

/** Data access for accounts. */
public interface AccountRepository extends JpaRepository<Account, Long> {

    /** Loads the account together with its transactions (balance, currency and history). */
    @Override
    @EntityGraph(attributePaths = "transactions")
    Optional<Account> findById(Long id);

    Optional<Account> findByAccountNumber(String accountNumber);
}
