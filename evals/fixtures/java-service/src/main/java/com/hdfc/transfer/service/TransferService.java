package com.hdfc.transfer.service;

import com.hdfc.transfer.dto.TransferRequest;
import com.hdfc.transfer.dto.TransferResponse;

/** Moves money between two accounts. */
public interface TransferService {

    TransferResponse transfer(TransferRequest request);
}
