package com.hdfc.savings.repository;

import com.hdfc.savings.entity.SavingsAccount;
import org.springframework.data.jpa.repository.JpaRepository;

/** Data access for savings accounts. */
public interface SavingsAccountRepository extends JpaRepository<SavingsAccount, Long> {
}
