package com.example.account.dto;

/**
 * Account details returned by GET /accounts/{accountId}.
 * Published in openapi/accounts-api.yaml and consumed by the mobile and web apps.
 */
public record AccountDetailsResponse(
        Long accountId,
        String maskedAccountNumber,
        String acctTyp,
        String status,
        String lastStatementDate) {
}
