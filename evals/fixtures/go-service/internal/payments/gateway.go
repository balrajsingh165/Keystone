package payments

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
)

type poster interface {
	Post(ctx context.Context, url string, body []byte) ([]byte, error)
}

// HTTPGateway submits payments to the payment gateway's REST API through the shared client.
type HTTPGateway struct {
	client poster
	url    string
}

// NewHTTPGateway returns a gateway that posts payments to url.
func NewHTTPGateway(client poster, url string) *HTTPGateway {
	return &HTTPGateway{client: client, url: url}
}

type gatewayReply struct {
	Reference string `json:"reference"`
	Status    string `json:"status"`
}

// Submit posts one payment and returns the gateway reference, or ErrRejected when the
// gateway declines it.
func (g *HTTPGateway) Submit(ctx context.Context, payment Payment) (string, error) {
	body, err := json.Marshal(map[string]any{
		"paymentId":      payment.ID,
		"beneficiaryRef": payment.BeneficiaryRef,
		"amountMinor":    payment.Amount.MinorUnits,
		"currency":       payment.Amount.Currency,
	})
	if err != nil {
		return "", fmt.Errorf("encode payment: %w", err)
	}
	raw, err := g.client.Post(ctx, g.url, body)
	if err != nil {
		return "", fmt.Errorf("post payment: %w", err)
	}
	var reply gatewayReply
	if err := json.Unmarshal(raw, &reply); err != nil {
		return "", fmt.Errorf("decode gateway reply: %w", err)
	}
	if reply.Status == "REJECTED" {
		return "", ErrRejected
	}
	if reply.Reference == "" {
		return "", errors.New("payments: gateway reply has no reference")
	}
	return reply.Reference, nil
}
