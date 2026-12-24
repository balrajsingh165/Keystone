// Demonstrates: JAVA-002, CORE-012
// File: deposit/dto/Money.java
/** Carries an amount together with its currency, rounded to that currency's minor units. */
public record Money(BigDecimal amount, Currency currency) {

    /** Refuses a missing amount or currency and fixes the scale once, half-even. */
    public Money {
        Objects.requireNonNull(amount, "amount");
        Objects.requireNonNull(currency, "currency");
        amount = amount.setScale(currency.getDefaultFractionDigits(), RoundingMode.HALF_EVEN);
    }

    /** Adds two amounts, refusing to mix currencies. */
    public Money plus(Money other) {
        if (!currency.equals(other.currency)) {
            throw new CurrencyMismatchException(currency, other.currency);
        }
        return new Money(amount.add(other.amount), currency);
    }
}

// File: deposit/service/CurrencyMismatchException.java
/** Signals an attempt to combine amounts in different currencies. */
public class CurrencyMismatchException extends ServiceException {

    /** Names both currency codes so the caller can see which pair was mixed. */
    public CurrencyMismatchException(Currency left, Currency right) {
        super(HttpStatus.UNPROCESSABLE_ENTITY, "CURRENCY_MISMATCH",
                "Cannot combine " + left.getCurrencyCode() + " with " + right.getCurrencyCode());
    }
}

// File: deposit/service/InvalidDepositTermsException.java
/** Signals deposit terms that cannot earn interest, such as a negative rate or term. */
public class InvalidDepositTermsException extends ServiceException {

    /** Carries a reason that is safe to show to the caller. */
    public InvalidDepositTermsException(String reason) {
        super(HttpStatus.UNPROCESSABLE_ENTITY, "INVALID_DEPOSIT_TERMS", reason);
    }
}

// File: deposit/service/DepositInterestService.java
/** Works out simple interest on a fixed deposit so every channel quotes the same figure. */
@Service
public class DepositInterestService {

    private static final BigDecimal DAYS_IN_YEAR = BigDecimal.valueOf(365);
    private static final BigDecimal HUNDRED = BigDecimal.valueOf(100);
    private static final int WORKING_SCALE = 10;

    /** Returns interest in the principal's currency, rounding half-even only once at the end. */
    public Money simpleInterest(Money principal, BigDecimal annualRatePercent, int termDays) {
        if (principal == null || annualRatePercent == null || annualRatePercent.signum() < 0 || termDays <= 0) {
            throw new InvalidDepositTermsException("Principal and rate are required, rate must be zero or more "
                    + "and term must be positive");
        }
        BigDecimal interest = principal.amount()
                .multiply(annualRatePercent)
                .multiply(BigDecimal.valueOf(termDays))
                .divide(HUNDRED.multiply(DAYS_IN_YEAR), WORKING_SCALE, RoundingMode.HALF_EVEN);
        return new Money(interest, principal.currency());
    }

    /** Returns what the customer receives at maturity: principal plus interest, same currency. */
    public Money maturityAmount(Money principal, BigDecimal annualRatePercent, int termDays) {
        return principal.plus(simpleInterest(principal, annualRatePercent, termDays));
    }
}
