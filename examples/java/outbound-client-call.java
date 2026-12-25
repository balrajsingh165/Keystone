// Demonstrates: JAVA-008, CORE-023
// File: kyc/config/KycClientProperties.java
/** Endpoint and limits for the KYC system, read from configuration so no URL or timeout is hard-coded. */
@Validated
@ConfigurationProperties(prefix = "example.clients.kyc")
public record KycClientProperties(
        @NotBlank String baseUrl,
        @NotNull Duration timeout,
        @Min(0) @Max(3) int maxRetries) {
}

// File: kyc/dto/KycStatusResponse.java
/** The KYC system's answer, limited to the fields this service needs. */
public record KycStatusResponse(String customerRef, String status) {
}

// File: kyc/service/KycUnavailableException.java
/** Signals that the KYC system did not answer in time, so callers get a typed 503. */
public class KycUnavailableException extends ServiceException {

    /** Keeps the outbound failure as the cause so the log shows where the call broke. */
    public KycUnavailableException(String customerRef, Throwable cause) {
        super(HttpStatus.SERVICE_UNAVAILABLE, "KYC_UNAVAILABLE", "KYC check unavailable: customerRef=" + customerRef, cause);
    }
}

// File: kyc/service/KycStatusService.java
/** Asks the KYC system for a customer's status before a high-value change is allowed. */
@Service
public class KycStatusService {

    private static final Logger log = LoggerFactory.getLogger(KycStatusService.class);

    private final SharedHttpClient httpClient;
    private final KycClientProperties properties;

    /** Receives the shared client and the validated limits; no raw HTTP client is ever built here. */
    public KycStatusService(SharedHttpClient httpClient, KycClientProperties properties) {
        this.httpClient = httpClient;
        this.properties = properties;
    }

    /** Calls through the shared client so the timeout, bounded retries and circuit breaker always apply. */
    public KycStatusResponse fetchStatus(String customerRef) {
        if (customerRef == null || customerRef.isBlank()) {
            throw new InvalidRequestException("customerRef is required");
        }
        CallOptions options = CallOptions.builder()
                .timeout(properties.timeout())
                .maxRetries(properties.maxRetries())
                .build();
        try {
            return httpClient.get(properties.baseUrl() + "/v1/kyc/{customerRef}",
                    KycStatusResponse.class, options, customerRef);
        } catch (OutboundCallException exception) {
            log.warn("KYC call failed for customerRef={} after {} retries", customerRef, properties.maxRetries(), exception);
            throw new KycUnavailableException(customerRef, exception);
        }
    }
}
