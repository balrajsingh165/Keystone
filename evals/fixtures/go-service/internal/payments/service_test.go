package payments

import (
	"context"
	"errors"
	"io"
	"log/slog"
	"testing"

	"hdfc.example/go-service/internal/money"
)

type fakeGateway struct {
	reference string
	err       error
}

func (f fakeGateway) Submit(_ context.Context, _ Payment) (string, error) {
	return f.reference, f.err
}

func TestSubmit(t *testing.T) {
	logger := slog.New(slog.NewTextHandler(io.Discard, nil))
	notifier := NewNotifier(func(context.Context, string, string) error { return nil }, logger)
	valid := Payment{ID: "PAY-0001", CustomerRef: "CUST-0001", BeneficiaryRef: "BEN-0001", Amount: money.New(150000, money.INR)}

	tests := []struct {
		name    string
		gateway fakeGateway
		payment Payment
		wantRef string
		wantErr error
	}{
		{name: "sent", gateway: fakeGateway{reference: "GW-REF-1"}, payment: valid, wantRef: "GW-REF-1"},
		{name: "missing id", gateway: fakeGateway{}, payment: Payment{Amount: money.New(100, money.INR)}, wantErr: ErrInvalidPayment},
		{name: "zero amount", gateway: fakeGateway{}, payment: Payment{ID: "PAY-0002"}, wantErr: ErrInvalidPayment},
		{name: "rejected", gateway: fakeGateway{err: ErrRejected}, payment: valid, wantErr: ErrRejected},
	}
	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			service := NewService(tc.gateway, notifier, logger)
			ref, err := service.Submit(context.Background(), tc.payment)
			if !errors.Is(err, tc.wantErr) {
				t.Fatalf("error = %v, want %v", err, tc.wantErr)
			}
			if ref != tc.wantRef {
				t.Fatalf("reference = %q, want %q", ref, tc.wantRef)
			}
		})
	}
}
