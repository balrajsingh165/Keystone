package com.example.statement.dto;

import java.math.BigDecimal;
import java.time.LocalDateTime;

/** One line of an account statement. */
public record StatementLine(String transactionRef, LocalDateTime bookedAt, String description,
                            BigDecimal amount, String currency) {
}
