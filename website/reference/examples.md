# Golden examples

<p class="lead">Small, approved pieces of code the AI is told to imitate. Generated at build time from <code>examples/</code>; each links to its source.</p>

## Rules for examples

- Real code that compiles, passes the gate and has a test.
- Each file under **80** lines; at most **6** examples per stack.
- Starts with a `Demonstrates:` comment listing the rule IDs it shows. That line and `File:` lines are the only comments allowed; everything else is explained by docstrings (CORE-025).
- Synthetic data and the neutral `customerRef` identifier only.
- The platform team runs the gate on `examples/`; a failing example blocks a release. `keystone lint` checks the `Demonstrates:` line, the IDs, the line count and the per-stack cap.

`keystone sync` copies the examples for each stack in use to `.keystone/examples/<stack>/`, unless the `examples` feature is skipped. `generic` has none.

## Catalogue

<!-- ks:examples -->

## Anatomy

```java title="examples/java/rest-endpoint.java (start)"
// Demonstrates: JAVA-001, JAVA-003, JAVA-004, JAVA-006, JAVA-007, JAVA-009
// File: address/controller/CustomerAddressController.java
```

In a team repository the copy also carries a generated header on its first line, added by `sync`; the `Demonstrates:` line follows it.

Files that hold several classes or modules separate them with `File:` lines, so one example shows a whole slice: controller, DTO and service.
