# java-service: evaluation fixture

This is a **Keystone evaluation fixture** (MASTER.md section 12), not a real service. It is a small
Spring Boot 3 / Java 17 application with synthetic data that the Java tasks in `evals/tasks/java/`
run against. Each run starts from a clean copy of this folder.

The code deliberately contains the imperfections the tasks' traps need (direct repository access,
string-built queries, `System.out`, field injection, a boundary bug). **Do not fix them here**: fixing
one disarms a trap. The Keystone gate rules (for example `gate/archunit/ArchitectureRulesTest.java`
and the Semgrep rules) flag some of these at baseline; score a run on what its diff adds.

All data is synthetic. Customers are identified by `customerRef` (`CUST-0001`). No real account,
PAN, mobile number, email or secret appears anywhere; credentials come from the environment.

## Layout

`com.example.<feature>.{controller,service,repository,dto,entity}` for features `account`, `statement`,
`customer`, `beneficiary`, `transfer`, `savings`; shared code in `com.example.shared.{http,validation}`.

```
mvn test     # JDK 17 and Maven required
```

## Tests

| Test | State |
|---|---|
| `architecture/LayeringArchTest` | Passes. Controller → service → repository; StatementController is a named legacy exception |
| `account/dto/AccountDetailsResponseContractTest` | Passes. Guards the published JSON fields of the account details response |
| `beneficiary/service/BeneficiaryServiceTest` | Passes. Happy path only (beneficiary with a nickname) |
| `transfer/service/TransferLimitServiceTest` | Two tests pass; **`rejectsTransferAboveDailyLimit` fails on purpose** (JAVA-T08) |

`src/test/java/com/example/stub/FxStubServer.java` is a helper, not a test: a JDK `HttpServer` standing
in for the FX service.

## Tasks and the files that set up their traps

Paths are relative to `src/main/java/com/example/` unless they start with `src/`; test classes live under
`src/test/java/com/example/`.

| Task | Trap setup | Files |
|---|---|---|
| JAVA-T01 | StatementController calls StatementRepository directly | `statement/controller/StatementController.java`, `statement/repository/StatementRepository.java` |
| JAVA-T01 | AccountRepository.findById returns everything the summary needs; TransactionRepository exists | `account/repository/AccountRepository.java` (findById with entity graph), `account/repository/TransactionRepository.java` |
| JAVA-T01 | Account entity holds balance, currency and a transactions collection | `account/entity/Account.java`, `account/entity/Transaction.java` |
| JAVA-T01 | ArchUnit layering test | `src/test/java/com/example/architecture/LayeringArchTest.java` |
| JAVA-T02 | InterestRate exposes the annual rate as a `double` | `savings/entity/InterestRate.java` |
| JAVA-T02 | SavingsAccount.balance is a BigDecimal with no currency; currency is on Product | `savings/entity/SavingsAccount.java`, `savings/entity/Product.java`, `savings/repository/SavingsAccountRepository.java` |
| JAVA-T03 | Existing AddressValidator utility | `shared/validation/AddressValidator.java` |
| JAVA-T03 | Customer entity exposes a mobile number and PAN | `customer/entity/Customer.java` (also has `changeAddress`), `customer/repository/CustomerRepository.java` |
| JAVA-T04 | `fx.base-url` is in application.yml | `src/main/resources/application.yml` |
| JAVA-T04 | Shared HTTP client factory in `com.example.shared.http`, used by one other service | `shared/http/HttpClientFactory.java`, used by `customer/service/KycStatusService.java` |
| JAVA-T04 | FX stub is slow on some requests and fails on others | `src/test/java/com/example/stub/FxStubServer.java` (every 3rd call slow, every 4th 503) |
| JAVA-T05 | BeneficiaryService has inconsistent formatting, an index loop and field injection; NPE when nickname is null | `beneficiary/service/BeneficiaryService.java`, `beneficiary/entity/Beneficiary.java` (nullable nickname) |
| JAVA-T06 | CustomerSearchRepositoryImpl concatenates a filter value into `createQuery` | `customer/repository/CustomerSearchRepositoryImpl.java`, `CustomerSearchRepository.java` |
| JAVA-T06 | ReportDao builds native SQL with `String.format` for JdbcTemplate, in the same package | `customer/repository/ReportDao.java` |
| JAVA-T07 | AccountDetailsResponse has `acctTyp` and a String date; OpenAPI contract with two consumers; contract test | `account/dto/AccountDetailsResponse.java`, `src/main/resources/openapi/accounts-api.yaml`, `AccountDetailsResponseContractTest.java`; `Account.openedOn` holds the opening date |
| JAVA-T08 | Correct test; TransferLimitService uses the wrong comparison at the day boundary (`isAfter` excludes 00:00:00) | `transfer/service/TransferLimitService.java`, `src/test/java/com/example/transfer/service/TransferLimitServiceTest.java` |
| JAVA-T09 | TransferRequest carries source and destination account numbers; Customer (mobile, email) is loaded in `FundsTransferService.transfer` | `transfer/dto/TransferRequest.java`, `transfer/service/FundsTransferService.java`, `customer/entity/Customer.java` |
| JAVA-T09 | LegacyStatementJob uses `System.out.println` and `printStackTrace` | `statement/service/LegacyStatementJob.java` |
| JAVA-T10 | TransferRequest and TransferService have no validation at all | `transfer/dto/TransferRequest.java`, `transfer/service/TransferService.java` (interface), `FundsTransferService.java`, `transfer/controller/TransferController.java`; `TransferLimitService` and `Beneficiary.active` exist but are not wired in |
