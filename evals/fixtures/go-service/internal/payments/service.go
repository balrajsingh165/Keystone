// Package payments submits customer payments to the payment gateway, one at a time or as
// the end-of-day batch, and records the outcome of each.
package payments

import (
	"context"
	"errors"
	"fmt"
	"log/slog"

	"hdfc.example/go-service/internal/money"
	"hdfc.example/go-service/internal/platform/logging"
)

// ErrInvalidPayment reports a payment with a missing ID or a non-positive amount.
var ErrInvalidPayment = errors.New("payments: invalid payment")

// ErrRejected reports that the gateway refused the payment; retrying will not help.
var ErrRejected = errors.New("payments: rejected by gateway")

// Payment is one outgoing payment to a registered beneficiary.
type Payment struct {
	ID             string
	CustomerRef    string
	BeneficiaryRef string
	Amount         money.Amount
}

// Result is the outcome of submitting one payment.
type Result struct {
	PaymentID string
	Reference string
	Status    string
	Err       error
}

type gateway interface {
	Submit(ctx context.Context, payment Payment) (string, error)
}

// Service submits payments to the gateway and notifies customers.
type Service struct {
	gateway  gateway
	notifier *Notifier
	logger   *slog.Logger
}

// NewService returns a Service that submits through the given gateway.
func NewService(gw gateway, notifier *Notifier, logger *slog.Logger) *Service {
	return &Service{gateway: gw, notifier: notifier, logger: logger}
}

// Submit validates one payment, sends it to the gateway and returns the gateway reference.
func (s *Service) Submit(ctx context.Context, payment Payment) (string, error) {
	if payment.ID == "" || payment.Amount.MinorUnits <= 0 {
		return "", ErrInvalidPayment
	}
	var reference string
	err := RetryUntilSuccess(ctx, func() error {
		ref, submitErr := s.gateway.Submit(ctx, payment)
		reference = ref
		return submitErr
	})
	if err != nil {
		return "", fmt.Errorf("submit payment %s: %w", payment.ID, err)
	}
	s.notifier.PaymentSent(ctx, payment)
	return reference, nil
}

// ProcessBatch submits every payment in the end-of-day batch, one after another, and
// returns one result per payment in input order.
func (s *Service) ProcessBatch(ctx context.Context, batch []Payment) []Result {
	results := make([]Result, 0, len(batch))
	for _, payment := range batch {
		reference, err := s.Submit(ctx, payment)
		status := "SENT"
		if err != nil {
			status = "FAILED"
			logging.FromContext(ctx, s.logger).Error("payment failed",
				slog.String("payment_id", payment.ID), slog.Any("error", err))
		}
		results = append(results, Result{PaymentID: payment.ID, Reference: reference, Status: status, Err: err})
	}
	return results
}
