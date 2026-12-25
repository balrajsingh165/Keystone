package com.example.transfer.dto;

import java.math.BigDecimal;

/** A funds transfer as submitted by the channel. */
public record TransferRequest(
        String customerRef,
        String sourceAccountNumber,
        String destinationAccountNumber,
        Long beneficiaryId,
        BigDecimal amount,
        String currency) {
}
