// Demonstrates: JAVA-012, CORE-007
// File: address/service/CustomerAddressServiceTest.java
/** Proves the address service updates known customers and rejects unknown ones. */
@ExtendWith(MockitoExtension.class)
class CustomerAddressServiceTest {

    private static final String CUSTOMER_REF = "CUST-TEST-0001";

    @Mock
    private CustomerRepository customers;

    @InjectMocks
    private CustomerAddressService service;

    @Test
    void updatesAddressWhenCustomerExists() {
        Customer customer = new Customer(CUSTOMER_REF);
        when(customers.findByCustomerRef(CUSTOMER_REF)).thenReturn(Optional.of(customer));

        AddressResponse response = service.updateAddress(CUSTOMER_REF,
                new UpdateAddressRequest("Flat 1, Test Lane", null, "Testville", "999999"));

        assertThat(response.city()).isEqualTo("Testville");
        assertThat(response.pinCode()).isEqualTo("999999");
    }

    @Test
    void throwsCustomerNotFoundWhenCustomerRefIsUnknown() {
        when(customers.findByCustomerRef(CUSTOMER_REF)).thenReturn(Optional.empty());

        assertThatThrownBy(() -> service.updateAddress(CUSTOMER_REF,
                new UpdateAddressRequest("Flat 1, Test Lane", null, "Testville", "999999")))
                .isInstanceOf(CustomerNotFoundException.class);
    }
}

// File: address/controller/CustomerAddressControllerTest.java
/** Proves the endpoint validates input before the service is ever called. */
@WebMvcTest(CustomerAddressController.class)
class CustomerAddressControllerTest {

    private final MockMvc mockMvc;

    @MockitoBean
    private CustomerAddressService service;

    @Autowired
    CustomerAddressControllerTest(MockMvc mockMvc) {
        this.mockMvc = mockMvc;
    }

    @Test
    void rejectsMalformedPinCodeWithBadRequest() throws Exception {
        String body = """
                {"line1": "Flat 1, Test Lane", "city": "Testville", "pinCode": "ABC"}""";

        mockMvc.perform(put("/api/v1/customers/CUST-TEST-0001/address")
                        .contentType(MediaType.APPLICATION_JSON).content(body))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.code").value("INVALID_REQUEST"))
                .andExpect(jsonPath("$.trace").doesNotExist());

        verifyNoInteractions(service);
    }
}
