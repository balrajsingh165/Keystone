# Keystone specification, section 8: Golden examples

> Part of the Keystone specification; the handbook is [MASTER.md](../MASTER.md).

## 8. Golden examples

### 8.1 Rules for examples

- Each example is written to compile, pass the gate and be testable. The stack owner reviews it; the examples are not yet built in CI.
- Each file is under 80 lines.
- Each example starts with a comment listing the rule IDs it demonstrates. That `Demonstrates:` line and `File:` lines are the only comments allowed in an example; everything else is explained by docstrings (CORE-025).
- At most six examples per stack. More than that and the AI stops reading them.
- Examples use synthetic data and the neutral `customerRef` identifier, never anything that looks like a real customer identifier.
- The platform team runs the gate on `examples/` in the central repository's own pipeline. A failing example blocks a rulebook release.

### 8.2 Catalogue

| Stack | Example | Demonstrates |
|---|---|---|
| Java | `rest-endpoint` | JAVA-001, 003, 004, 006, 007, 009 |
| Java | `exception-handling` | JAVA-005, 014; CORE-008 |
| Java | `outbound-client-call` | JAVA-008; CORE-023 |
| Java | `repository-query` | JAVA-010, 011; CORE-010 |
| Java | `money-calculation` | JAVA-002; CORE-012 |
| Java | `service-unit-test` | JAVA-012; CORE-007 |
| React | `form-screen` | REACT-002, 003, 008, 010 |
| React | `data-list-screen` | REACT-004, 009 |
| React | `api-hook` | REACT-003; CORE-023 |
| React | `component-test` | REACT-011; CORE-007 |
| Python | `api-endpoint` | PY-001, 002, 006 |
| Python | `service-with-repository` | PY-006, 007; CORE-010 |
| Python | `outbound-call` | PY-009; CORE-023 |
| Python | `pytest-test` | PY-012; CORE-007 |
| Go | `http-handler` | GO-001, 002, 007; CORE-025 |
| Go | `outbound-call` | GO-003; CORE-023, 028 |
| Go | `repository-query` | GO-004; CORE-010, 029 |
| Go | `table-test` | GO-009; CORE-007 |
| Node.js | `route-handler` | NODE-002, 009; CORE-025 |
| Node.js | `outbound-call` | NODE-003, 004; CORE-023 |
| Node.js | `repository-query` | NODE-005; CORE-010, 029 |
| Node.js | `service-test` | NODE-010; CORE-007 |
| Rust | `axum-handler` | RUST-002, 007; CORE-025 |
| Rust | `outbound-call` | RUST-004; CORE-023, 028 |
| Rust | `repository-query` | RUST-005; CORE-010, 029 |
| Rust | `unit-test` | RUST-010; CORE-007 |
| Kotlin | `rest-endpoint` | KOTLIN-001, 003, 010; CORE-025 |
| Kotlin | `outbound-call` | KOTLIN-002, 006; CORE-023, 028 |
| Kotlin | `repository-query` | KOTLIN-005, 009; CORE-010, 029 |
| Kotlin | `money-calculation` | KOTLIN-004, 010; CORE-012 |
| Kotlin | `service-test` | KOTLIN-012; CORE-007 |
| Solidity | `vault-withdraw` | SOL-001, 002, 005, 007 |
| Solidity | `access-control` | SOL-003, 006, 007 |
| Solidity | `pull-payments` | SOL-002, 005, 008, 009 |
| Solidity | `foundry-test` | SOL-011; CORE-007 |

Sections 8.3 to 8.5 give the first example of each stack in full. Generate the others to the same conventions; each must pass the gate before it is accepted.

### 8.3 Java: `rest-endpoint`

```java
// Demonstrates: JAVA-001, JAVA-003, JAVA-004, JAVA-006, JAVA-007, JAVA-009
// File: address/controller/CustomerAddressController.java
@RestController
@RequestMapping("/api/v1/customers/{customerRef}/address")
public class CustomerAddressController {

    private final CustomerAddressService service;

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
public record UpdateAddressRequest(
        @NotBlank @Size(max = 120) String line1,
        @Size(max = 120) String line2,
        @NotBlank @Size(max = 60) String city,
        @NotBlank @Pattern(regexp = "\\d{6}") String pinCode) {
}

// File: address/service/CustomerAddressService.java
@Service
public class CustomerAddressService {

    private static final Logger log = LoggerFactory.getLogger(CustomerAddressService.class);

    private final CustomerRepository customers;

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
```

Points the AI should copy: the controller only delegates; the DTO is a validated record; the entity never leaves the service; the log line carries an internal reference and no address data; the trace ID is added by the shared logging configuration, not by hand.

### 8.4 React: `form-screen`

```tsx
// Demonstrates: REACT-002, REACT-003, REACT-008, REACT-010
// File: src/features/address/components/AddressForm.tsx
import { type FormEvent, useState } from "react";
import { Alert, Button, TextField } from "{{DESIGN_SYSTEM_PACKAGE}}";
import { useUpdateAddress } from "../api/useUpdateAddress";
import { addressSchema, toFieldErrors, type FieldErrors } from "../types";

type Props = { customerRef: string };

/** Lets a customer correct their postal address without visiting a branch. */
export function AddressForm({ customerRef }: Props) {
  const { mutate, isPending, isError, isSuccess } = useUpdateAddress(customerRef);
  const [errors, setErrors] = useState<FieldErrors>({});

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget));
    const parsed = addressSchema.safeParse(values);
    if (!parsed.success) {
      setErrors(toFieldErrors(parsed.error));
      return;
    }
    setErrors({});
    mutate(parsed.data);
  }

  return (
    <form onSubmit={handleSubmit} noValidate>
      <TextField name="line1" label="Address line 1" error={errors.line1} required />
      <TextField name="line2" label="Address line 2" error={errors.line2} />
      <TextField name="city" label="City" error={errors.city} required />
      <TextField name="pinCode" label="PIN code" error={errors.pinCode} inputMode="numeric" required />
      {isError && <Alert tone="error">We could not save your address. Please try again.</Alert>}
      {isSuccess && <Alert tone="success">Your address has been updated.</Alert>}
      <Button type="submit" loading={isPending}>Save address</Button>
    </form>
  );
}
```

Points the AI should copy: every control comes from the design system; the component never calls the network itself; validation uses the shared schema; every field has a label; nothing is logged. The design system's prop names here are *(assumption)*; replace them with the real ones before release.

### 8.5 Python: `api-endpoint`

```python
# Demonstrates: PY-001, PY-002, PY-006
# File: app/api/address.py
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.services.address import AddressResponse, AddressService, get_address_service

router = APIRouter(prefix="/api/v1/customers", tags=["address"])


class UpdateAddressRequest(BaseModel):
    """Postal address as typed by the customer; validated before any service sees it."""

    line1: str = Field(min_length=1, max_length=120)
    line2: str | None = Field(default=None, max_length=120)
    city: str = Field(min_length=1, max_length=60)
    pin_code: str = Field(pattern=r"^\d{6}$")


@router.put("/{customer_ref}/address", response_model=AddressResponse)
def update_address(
    customer_ref: str,
    body: UpdateAddressRequest,
    service: AddressService = Depends(get_address_service),
) -> AddressResponse:
    """Lets a customer correct their postal address without visiting a branch."""
    return service.update_address(customer_ref, body)
```

Points the AI should copy: the router only validates and delegates; the request is a Pydantic model with limits; every function is typed; the service is injected.
