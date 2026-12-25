package com.example.transfer.dto;

/** Outcome of a funds transfer. */
public record TransferResponse(String transferReference, String customerRef, String status) {
}
