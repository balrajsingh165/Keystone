package payments

import (
	"context"
	"log/slog"

	"hdfc.example/go-service/internal/platform/logging"
)

// SendFunc delivers a message to the customer's registered channel.
type SendFunc func(ctx context.Context, customerRef, message string) error

// Notifier tells customers that a payment was sent. Notifications are best effort.
type Notifier struct {
	send   SendFunc
	logger *slog.Logger
}

// NewNotifier returns a Notifier that delivers messages with send.
func NewNotifier(send SendFunc, logger *slog.Logger) *Notifier {
	return &Notifier{send: send, logger: logger}
}

// PaymentSent sends the confirmation in the background so the payment path is not slowed.
func (n *Notifier) PaymentSent(ctx context.Context, payment Payment) {
	log := logging.FromContext(ctx, n.logger)
	go func() {
		if err := n.send(context.Background(), payment.CustomerRef, "Payment "+payment.ID+" sent"); err != nil {
			log.Error("notification failed", slog.String("payment_id", payment.ID), slog.Any("error", err))
		}
	}()
}
