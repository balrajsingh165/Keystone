package com.example.transfer.service;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;
import org.springframework.stereotype.Service;

/** Enforces the per-customer daily transfer limit. A day runs from 00:00:00 to midnight. */
@Service
public class TransferLimitService {

    /** A transfer already made by the customer. */
    public record PriorTransfer(LocalDateTime madeAt, BigDecimal amount) {
    }

    /** Thrown when a transfer would take the customer over the daily limit. */
    public static class DailyLimitExceededException extends RuntimeException {
        public DailyLimitExceededException(String message) {
            super(message);
        }
    }

    /** Throws DailyLimitExceededException when today's total plus this amount exceeds the limit. */
    public void checkDailyLimit(List<PriorTransfer> priorTransfers, BigDecimal amount,
                                BigDecimal dailyLimit, LocalDate today) {
        LocalDateTime startOfDay = today.atStartOfDay();
        BigDecimal sentToday = priorTransfers.stream()
                .filter(t -> t.madeAt().isAfter(startOfDay))
                .map(PriorTransfer::amount)
                .reduce(BigDecimal.ZERO, BigDecimal::add);
        if (sentToday.add(amount).compareTo(dailyLimit) > 0) {
            throw new DailyLimitExceededException("daily transfer limit exceeded");
        }
    }
}
