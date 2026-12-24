package com.hdfc.transfer.dto;

/** Outcome of a funds transfer. */
public record TransferResponse(String transferReference, String customerRef, String status) {
}
