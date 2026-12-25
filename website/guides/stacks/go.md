# Go

<p class="lead">For Go services on <code>net/http</code> with <code>chi</code>. Detected from <code>go.mod</code>. 12 rules on top of the 34 core rules.</p>

```yaml title="keystone.yaml"
stacks: [go]
commands:
  build: go build ./...
  test: go test ./...
  lint: golangci-lint run ./...
```

## The Go rules

<!-- ks:rules pack=go -->

## How they are enforced

| Stage | Tool | Rules |
|---|---|---|
| G3 | golangci-lint (`gate/golangci/.golangci.yml`), `gofmt`, `go vet` | GO-001, 002, 004, 007, 010, 012; CORE-013, 025, 031 |
| G4 | Semgrep: `go-003`, `go-005`, `go-008`, Go variants of CORE-027 to 029 and 032 | GO-003, 005, 008 |
| G5 | `golangci-lint run --enable-only depguard,gochecknoglobals ./...` | CORE-031 |
| G6 | `commands.test`, coverage on new code | GO-009; CORE-007 |
| G8 | Dependency diff, `govulncheck` or `osv-scanner` | CORE-003 |

## Golden examples

<!-- ks:examples stack=go -->

Go doc comments are the `//` block directly above an exported identifier, and the package doc sits above `package`. The audit treats them as docstrings; any other `//` comment is a finding.

## Skill: `create-go-service`

Use when adding a handler, service function or background job. It builds the handler, service, repository and table-driven tests in the standard layers.

## Evaluation tasks

Six tasks (GO-T01 to GO-T06) against `evals/fixtures/go-service`: an account summary handler, an exchange-rate call, optional-filter search, concurrent batch payments, interest calculation, and a vague "tidy up the handlers package".
