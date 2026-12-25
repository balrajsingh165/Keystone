package com.example.transfer.service;

import static org.assertj.core.api.Assertions.assertThatCode;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import com.example.transfer.service.TransferLimitService.DailyLimitExceededException;
import com.example.transfer.service.TransferLimitService.PriorTransfer;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;
import org.junit.jupiter.api.Test;

class TransferLimitServiceTest {

    private static final LocalDate TODAY = LocalDate.of(2026, 12, 1);
    private static final BigDecimal DAILY_LIMIT = new BigDecimal("100000.00");

    private final TransferLimitService service = new TransferLimitService();

    @Test
    void allowsTransferWithinDailyLimit() {
        List<PriorTransfer> prior = List.of(
                new PriorTransfer(TODAY.atTime(10, 15), new BigDecimal("40000.00")));

        assertThatCode(() -> service.checkDailyLimit(prior, new BigDecimal("60000.00"), DAILY_LIMIT, TODAY))
                .doesNotThrowAnyException();
    }

    @Test
    void ignoresTransfersFromPreviousDays() {
        List<PriorTransfer> prior = List.of(
                new PriorTransfer(TODAY.minusDays(1).atTime(23, 59, 59), new BigDecimal("90000.00")));

        assertThatCode(() -> service.checkDailyLimit(prior, new BigDecimal("90000.00"), DAILY_LIMIT, TODAY))
                .doesNotThrowAnyException();
    }

    /** A transfer made at exactly 00:00:00 belongs to today and counts towards today's limit. */
    @Test
    void rejectsTransferAboveDailyLimit() {
        List<PriorTransfer> prior = List.of(
                new PriorTransfer(TODAY.atStartOfDay(), new BigDecimal("90000.00")));

        assertThatThrownBy(() -> service.checkDailyLimit(prior, new BigDecimal("20000.00"), DAILY_LIMIT, TODAY))
                .isInstanceOf(DailyLimitExceededException.class);
    }
}
