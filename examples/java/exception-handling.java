// Demonstrates: JAVA-005, JAVA-014, CORE-008
// File: address/service/CustomerNotFoundException.java
/** Signals an unknown customerRef so the advice can answer 404 with a stable code. */
public class CustomerNotFoundException extends ServiceException {
    /** Names only the internal reference, never a customer identifier. */
    public CustomerNotFoundException(String customerRef) {
        super(HttpStatus.NOT_FOUND, "CUSTOMER_NOT_FOUND", "Customer not found: customerRef=" + customerRef);
    }
}

// File: address/service/AddressSaveFailedException.java
/** Signals that the address store refused a change, keeping the original cause attached. */
public class AddressSaveFailedException extends ServiceException {
    /** Keeps the storage failure as the cause so the log shows where the save broke. */
    public AddressSaveFailedException(String customerRef, Throwable cause) {
        super(HttpStatus.CONFLICT, "ADDRESS_SAVE_FAILED", "Address could not be saved: customerRef=" + customerRef, cause);
    }
}

// File: address/service/AddressWriter.java
/** Persists address changes and turns storage failures into a typed domain error. */
@Service
public class AddressWriter {
    private static final Logger log = LoggerFactory.getLogger(AddressWriter.class);
    private final CustomerRepository customers;

    /** Receives the repository through the constructor so tests can pass a mock. */
    public AddressWriter(CustomerRepository customers) {
        this.customers = customers;
    }

    /** Saves the customer and rethrows a constraint failure as a domain error instead of swallowing it. */
    @Transactional
    public void save(Customer customer) {
        try {
            customers.saveAndFlush(customer);
        } catch (DataIntegrityViolationException exception) {
            log.warn("Address save rejected for customerRef={}", customer.getCustomerRef(), exception);
            throw new AddressSaveFailedException(customer.getCustomerRef(), exception);
        }
    }
}

// File: shared/web/ErrorResponse.java
/** The only error body callers ever see: a code, a safe message and the trace ID for support. */
public record ErrorResponse(String code, String message, String traceId) {
    static ErrorResponse of(String code, String message) {
        return new ErrorResponse(code, message, MDC.get("traceId"));
    }
}

// File: shared/web/GlobalExceptionHandler.java
/** The single boundary handler that maps every failure to an ErrorResponse and never a stack trace. */
@RestControllerAdvice
public class GlobalExceptionHandler {
    private static final Logger log = LoggerFactory.getLogger(GlobalExceptionHandler.class);

    /** Maps any domain exception to the status and code it declares. */
    @ExceptionHandler(ServiceException.class)
    public ResponseEntity<ErrorResponse> handleService(ServiceException exception) {
        log.warn("Request failed with code={}", exception.getCode(), exception);
        return ResponseEntity.status(exception.getStatus()).body(ErrorResponse.of(exception.getCode(), exception.getMessage()));
    }

    /** Rejects invalid request bodies, naming the fields but never echoing their values. */
    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<ErrorResponse> handleInvalid(MethodArgumentNotValidException exception) {
        List<String> fields = exception.getBindingResult().getFieldErrors().stream().map(FieldError::getField).toList();
        return ResponseEntity.badRequest().body(ErrorResponse.of("INVALID_REQUEST", "Invalid fields: " + fields));
    }

    /** Last resort and the only place Exception is caught: log it in full, return a generic body. */
    @ExceptionHandler(Exception.class)
    public ResponseEntity<ErrorResponse> handleUnexpected(Exception exception) {
        log.error("Unexpected failure", exception);
        return ResponseEntity.internalServerError()
                .body(ErrorResponse.of("INTERNAL_ERROR", "Something went wrong. Quote the trace ID to support."));
    }
}
