# Java

<p class="lead">For Spring Boot services. Detected from <code>pom.xml</code>, <code>build.gradle</code> or <code>build.gradle.kts</code>. 15 rules on top of the 34 core rules.</p>

```yaml title="keystone.yaml"
stacks: [java]
commands:
  build: ./mvnw -q -DskipTests package
  test: ./mvnw -q test
  lint: ./mvnw -q checkstyle:check
```

## The Java rules

<!-- ks:rules pack=java -->

## How they are enforced

| Stage | Tool | Rules |
|---|---|---|
| G3 | `commands.lint` (Java static analysis) | JAVA-011 warnings; CORE-013 |
| G4 | Semgrep: `java-002`, `java-007`, `java-008`, `java-010`, `java-013`, `java-014`, plus the Java variants of the core rules | JAVA-002, 007, 008, 010, 013, 014 |
| G5 | ArchUnit `ArchitectureRulesTest` via `./mvnw -q -Dtest=ArchitectureRulesTest test` | JAVA-001, 003, 004, 006, 015; CORE-031 |
| G6 | `commands.test`, SonarQube coverage on new code | JAVA-012; CORE-007 |

Adopt the ArchUnit test as described in [Linters per stack](../linters.md#archunit-for-java).

## Golden examples

Copied to `.keystone/examples/java/`. Each file holds several classes, marked with `// File:` lines.

<!-- ks:examples stack=java -->

## Skill: `create-java-api`

Use when adding a REST endpoint. It searches for existing code first, then builds records with Bean Validation, the service with `@Transactional`, the repository method with bound parameters, a thin controller, domain exceptions, and service and controller tests, and finishes with `review-my-code`.

## Evaluation tasks

`evals/tasks/java/` holds ten tasks (JAVA-T01 to JAVA-T10) against the fixture `evals/fixtures/java-service`: an account summary endpoint, interest calculation, address update, an exchange-rate call, a null-pointer fix, a name search, an added response field, a failing test, audit logging and a deliberately vague validation request.
