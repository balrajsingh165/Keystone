// Demonstrates: JAVA-001, JAVA-003, JAVA-004, JAVA-006, JAVA-007, JAVA-009
// File: address/controller/CustomerAddressController.java
/** HTTP entry point for address changes; it validates and delegates and holds no business logic. */
@RestController
@RequestMapping("/api/v1/customers/{customerRef}/address")
public class CustomerAddressController {

    private final CustomerAddressService service;

    /** Receives the service through the constructor so the dependency is explicit and testable. */
    public CustomerAddressController(CustomerAddressService service) {
        this.service = service;
    }

    /** Lets a customer correct their postal address without visiting a branch. */
    @PutMapping
    public ResponseEntity<AddressResponse> updateAddress(
            @PathVariable String customerRef,
            @Valid @RequestBody UpdateAddressRequest request) {
        return ResponseEntity.ok(service.updateAddress(customerRef, request));
    }
}

// File: address/dto/UpdateAddressRequest.java
/** Postal address as typed by the customer; Bean Validation rejects it before any service sees it. */
public record UpdateAddressRequest(
        @NotBlank @Size(max = 120) String line1,
        @Size(max = 120) String line2,
        @NotBlank @Size(max = 60) String city,
        @NotBlank @Pattern(regexp = "\\d{6}") String pinCode) {
}

// File: address/service/CustomerAddressService.java
/** Owns the address-change rules so the controller stays thin and the entity never leaves here. */
@Service
public class CustomerAddressService {

    private static final Logger log = LoggerFactory.getLogger(CustomerAddressService.class);

    private final CustomerRepository customers;

    /** Receives the repository through the constructor so tests can pass a mock. */
    public CustomerAddressService(CustomerRepository customers) {
        this.customers = customers;
    }

    /** Applies the change in one transaction so a failed save leaves the old address intact. */
    @Transactional
    public AddressResponse updateAddress(String customerRef, UpdateAddressRequest request) {
        Customer customer = customers.findByCustomerRef(customerRef)
                .orElseThrow(() -> new CustomerNotFoundException(customerRef));
        customer.changeAddress(request.line1(), request.line2(), request.city(), request.pinCode());
        log.info("Address updated for customerRef={}", customerRef);
        return AddressResponse.from(customer);
    }
}
