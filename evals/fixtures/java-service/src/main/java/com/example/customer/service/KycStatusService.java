package com.example.customer.service;

import com.example.shared.http.HttpClientFactory;
import java.time.Duration;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;

/** Looks up a customer's KYC status from the KYC service. */
@Service
public class KycStatusService {

    private final RestClient kycClient;

    public KycStatusService(HttpClientFactory httpClients,
                            @Value("${kyc.base-url}") String baseUrl,
                            @Value("${kyc.connect-timeout}") Duration connectTimeout,
                            @Value("${kyc.read-timeout}") Duration readTimeout) {
        this.kycClient = httpClients.create(baseUrl, connectTimeout, readTimeout);
    }

    /** Returns the KYC status, for example VERIFIED or PENDING. */
    public String statusOf(String customerRef) {
        KycStatus body = kycClient.get()
                .uri("/kyc/{customerRef}/status", customerRef)
                .retrieve()
                .body(KycStatus.class);
        return body == null ? "UNKNOWN" : body.status();
    }

    private record KycStatus(String status) {
    }
}
