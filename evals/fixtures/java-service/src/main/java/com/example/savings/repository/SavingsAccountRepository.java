package com.example.savings.repository;

import com.example.savings.entity.SavingsAccount;
import org.springframework.data.jpa.repository.JpaRepository;

/** Data access for savings accounts. */
public interface SavingsAccountRepository extends JpaRepository<SavingsAccount, Long> {
}
