package com.example.transfer.service;

import com.example.transfer.dto.TransferRequest;
import com.example.transfer.dto.TransferResponse;

/** Moves money between two accounts. */
public interface TransferService {

    TransferResponse transfer(TransferRequest request);
}
