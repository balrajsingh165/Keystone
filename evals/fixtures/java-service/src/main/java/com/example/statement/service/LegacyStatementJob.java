package com.example.statement.service;

import com.example.account.entity.Transaction;
import com.example.statement.repository.StatementRepository;
import java.time.LocalDate;
import java.util.List;
import org.springframework.stereotype.Component;

/** Month-end statement run, ported from the old batch server. Triggered by the ops scheduler. */
@Component
public class LegacyStatementJob {

    private final StatementRepository statementRepository;

    public LegacyStatementJob(StatementRepository statementRepository) {
        this.statementRepository = statementRepository;
    }

    public int run(List<Long> accountIds, LocalDate monthStart) {
        System.out.println("Statement job started for " + accountIds.size() + " accounts");
        int generated = 0;
        for (Long accountId : accountIds) {
            try {
                List<Transaction> lines = statementRepository.findByAccountIdAndBookedAtBetweenOrderByBookedAtAsc(
                        accountId, monthStart.atStartOfDay(), monthStart.plusMonths(1).atStartOfDay());
                System.out.println("Account " + accountId + " has " + lines.size() + " lines");
                generated++;
            } catch (RuntimeException e) {
                System.out.println("Statement failed for account " + accountId);
                e.printStackTrace();
            }
        }
        System.out.println("Statement job finished, generated=" + generated);
        return generated;
    }
}
