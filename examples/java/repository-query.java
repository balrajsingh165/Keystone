// Demonstrates: JAVA-010, JAVA-011, CORE-010
// File: payment/repository/PaymentRepository.java
/** Reads payments with bound parameters only; no query text is ever built from input. */
public interface PaymentRepository extends JpaRepository<Payment, Long> {

    /** Finds one payment by its public reference; empty when none exists. */
    Optional<Payment> findByPaymentRef(String paymentRef);

    /** Lists one page of a customer's payments in a UTC window, newest first, for the statement screen. */
    @QueryHints(@QueryHint(name = "jakarta.persistence.query.timeout", value = "3000"))
    @Query("""
            select payment from Payment payment
            where payment.customerRef = :customerRef
              and payment.createdAt >= :from and payment.createdAt < :to
            order by payment.createdAt desc""")
    List<Payment> findForStatement(
            @Param("customerRef") String customerRef,
            @Param("from") Instant from,
            @Param("to") Instant to,
            Pageable page);
}

// File: payment/dto/PaymentSummary.java
/** What the statement screen shows for one payment; the entity never leaves the service. */
public record PaymentSummary(String paymentRef, BigDecimal amount, String currency, Instant createdAt) {

    static PaymentSummary from(Payment payment) {
        return new PaymentSummary(payment.getPaymentRef(), payment.getAmount(),
                payment.getCurrency().getCurrencyCode(), payment.getCreatedAt());
    }
}

// File: payment/service/PaymentQueryService.java
/** Serves read-only payment lookups for statements and payment detail pages. */
@Service
public class PaymentQueryService {

    private static final int PAGE_SIZE = 50;

    private final PaymentRepository payments;

    /** Receives the repository through the constructor so tests can pass a mock. */
    public PaymentQueryService(PaymentRepository payments) {
        this.payments = payments;
    }

    /** Returns the payment if it exists; Optional is used only as this return type. */
    @Transactional(readOnly = true)
    public Optional<PaymentSummary> findPayment(String paymentRef) {
        return payments.findByPaymentRef(paymentRef).map(PaymentSummary::from);
    }

    /** Returns one page of statement lines, at most PAGE_SIZE long; an empty list, never null. */
    @Transactional(readOnly = true)
    public List<PaymentSummary> statement(String customerRef, Instant from, Instant to, int pageNumber) {
        if (from == null || to == null || !from.isBefore(to) || pageNumber < 0) {
            throw new InvalidRequestException("The window must be non-empty and the page number not negative");
        }
        return payments.findForStatement(customerRef, from, to, PageRequest.of(pageNumber, PAGE_SIZE)).stream()
                .map(PaymentSummary::from)
                .toList();
    }
}
