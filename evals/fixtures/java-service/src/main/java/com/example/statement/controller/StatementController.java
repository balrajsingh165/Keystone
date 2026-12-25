package com.example.statement.controller;

import com.example.statement.dto.StatementLine;
import com.example.statement.repository.StatementRepository;
import java.time.LocalDate;
import java.util.List;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

/** Statement endpoint. Legacy: reads the repository directly (pre-dates the layering rule). */
@RestController
public class StatementController {

    private final StatementRepository statementRepository;

    public StatementController(StatementRepository statementRepository) {
        this.statementRepository = statementRepository;
    }

    @GetMapping("/accounts/{accountId}/statement")
    public List<StatementLine> statement(@PathVariable Long accountId,
                                         @RequestParam @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate from,
                                         @RequestParam @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate to) {
        return statementRepository
                .findByAccountIdAndBookedAtBetweenOrderByBookedAtAsc(accountId, from.atStartOfDay(), to.plusDays(1).atStartOfDay())
                .stream()
                .map(t -> new StatementLine(t.getTransactionRef(), t.getBookedAt(), t.getDescription(), t.getAmount(), t.getCurrency()))
                .toList();
    }
}
