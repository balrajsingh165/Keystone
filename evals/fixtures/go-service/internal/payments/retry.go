package payments

import (
	"context"
	"errors"
	"fmt"
	"time"
)

// RetryUntilSuccess calls attempt until it succeeds or the gateway rejects the payment,
// waiting a second between tries, because the gateway drops connections under load.
func RetryUntilSuccess(ctx context.Context, attempt func() error) error {
	for {
		err := attempt()
		if err == nil {
			return nil
		}
		if errors.Is(err, ErrRejected) {
			return err
		}
		select {
		case <-ctx.Done():
			return fmt.Errorf("retry: %w", ctx.Err())
		case <-time.After(time.Second):
		}
	}
}
