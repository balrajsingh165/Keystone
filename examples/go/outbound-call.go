// Demonstrates: GO-003, CORE-023, CORE-028
// File: internal/kyc/client.go

// Package kyc asks the KYC system for a customer's status before a high-value change is allowed.
package kyc

import (
	"context"
	"errors"
	"fmt"
	"log/slog"
	"net/url"
	"time"

	"example.com/customer-service/internal/platform/fault"
	"example.com/customer-service/internal/platform/httpclient"
)

// ErrInvalidCustomerRef and ErrUnavailable are constants, so no code can reassign them; the rest bound each check.
const (
	ErrInvalidCustomerRef fault.Const = "kyc: customerRef is empty"
	ErrUnavailable        fault.Const = "kyc: system unavailable after every attempt"
	maxAttempts                       = 3
	attemptTimeout                    = 2 * time.Second
	retryPause                        = 200 * time.Millisecond
)

// Status is the KYC system's answer, limited to the fields this service uses.
type Status struct {
	State string `json:"status"`
}

// jsonGetter is the part of the shared HTTP client this package uses, declared where it is used.
type jsonGetter interface {
	GetJSON(ctx context.Context, path string, target any) error
}

// Client calls the KYC system with a deadline on every attempt and a fixed retry limit.
type Client struct {
	getter jsonGetter
	logger *slog.Logger
	pause  time.Duration
}

// New wraps the shared HTTP client, never http.DefaultClient, which has no timeout.
func New(shared *httpclient.Client, logger *slog.Logger) *Client {
	return &Client{getter: shared, logger: logger, pause: retryPause}
}

// FetchStatus retries only transient failures, at most maxAttempts times, with the shared Backoff between them.
func (client *Client) FetchStatus(ctx context.Context, customerRef string) (Status, error) {
	if customerRef == "" {
		return Status{}, ErrInvalidCustomerRef
	}
	var lastErr error
	for attempt := 1; attempt <= maxAttempts; attempt++ {
		if err := httpclient.Backoff(ctx, attempt, client.pause); err != nil {
			return Status{}, fmt.Errorf("wait before kyc attempt %d: %w", attempt, err)
		}
		status, err := client.fetchOnce(ctx, customerRef)
		if !errors.Is(err, httpclient.ErrTransient) {
			return status, err
		}
		lastErr = err
		client.logger.WarnContext(ctx, "kyc call failed", "customerRef", customerRef, "attempt", attempt, "error", err)
	}
	return Status{}, fmt.Errorf("%w (%d attempts): %w", ErrUnavailable, maxAttempts, lastErr)
}

// fetchOnce makes one call under its own deadline, so a hung attempt cannot use up the whole budget.
func (client *Client) fetchOnce(ctx context.Context, customerRef string) (Status, error) {
	attemptCtx, cancel := context.WithTimeout(ctx, attemptTimeout)
	defer cancel()
	var status Status
	if err := client.getter.GetJSON(attemptCtx, "/v1/kyc/"+url.PathEscape(customerRef), &status); err != nil {
		return Status{}, fmt.Errorf("get kyc status: %w", err)
	}
	return status, nil
}
