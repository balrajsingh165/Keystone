// Demonstrates: GO-009, CORE-007
// File: internal/kyc/client_test.go

// Package kyc tests prove the retry rules of FetchStatus with a scripted client and no network.
package kyc

import (
	"context"
	"errors"
	"fmt"
	"log/slog"
	"testing"

	"example.com/customer-service/internal/platform/httpclient"
)

const testCustomerRef = "CUST-TEST-0001"

// scriptedGetter replays one prepared result per call, so a test never touches the network.
type scriptedGetter struct {
	results []error
	calls   int
}

// GetJSON returns the next scripted error, or fills target with a verified status.
func (getter *scriptedGetter) GetJSON(_ context.Context, _ string, target any) error {
	if getter.calls >= len(getter.results) {
		return errors.New("scriptedGetter: more calls than scripted results")
	}
	result := getter.results[getter.calls]
	getter.calls++
	if result != nil {
		return result
	}
	status, isStatus := target.(*Status)
	if !isStatus {
		return errors.New("scriptedGetter: target is not a *Status")
	}
	*status = Status{State: "VERIFIED"}
	return nil
}

// TestFetchStatus proves the client retries only transient failures and stops at maxAttempts.
func TestFetchStatus(t *testing.T) {
	transient := fmt.Errorf("simulated timeout: %w", httpclient.ErrTransient)
	rejected := errors.New("simulated 404 from the KYC system")
	testCases := []struct {
		name        string
		customerRef string
		results     []error
		wantError   error
		wantCalls   int
	}{
		{"returns the status on first success", testCustomerRef, []error{nil}, nil, 1},
		{"retries a transient failure then succeeds", testCustomerRef, []error{transient, nil}, nil, 2},
		{"gives up after max attempts", testCustomerRef, []error{transient, transient, transient}, ErrUnavailable, maxAttempts},
		{"does not retry a rejection", testCustomerRef, []error{rejected}, rejected, 1},
		{"rejects an empty customerRef without calling", "", nil, ErrInvalidCustomerRef, 0},
	}
	for _, testCase := range testCases {
		t.Run(testCase.name, func(t *testing.T) {
			getter := &scriptedGetter{results: testCase.results}
			client := &Client{getter: getter, logger: slog.New(slog.DiscardHandler), pause: 0}

			status, err := client.FetchStatus(t.Context(), testCase.customerRef)

			if !errors.Is(err, testCase.wantError) {
				t.Fatalf("error = %v, want %v", err, testCase.wantError)
			}
			if getter.calls != testCase.wantCalls {
				t.Errorf("calls = %d, want %d", getter.calls, testCase.wantCalls)
			}
			if err == nil && status.State != "VERIFIED" {
				t.Errorf("state = %q, want VERIFIED", status.State)
			}
		})
	}
}
