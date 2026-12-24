// Package logging provides the shared structured logger, built on log/slog, so every
// component logs in one JSON format and request-path lines carry the trace ID.
package logging

import (
	"context"
	"log/slog"
	"os"
)

type traceKey struct{}

// New returns the shared JSON logger used by every package in the service.
func New() *slog.Logger {
	return slog.New(slog.NewJSONHandler(os.Stdout, &slog.HandlerOptions{Level: slog.LevelInfo}))
}

// WithTraceID stores the request trace ID in the context so later log lines can carry it.
func WithTraceID(ctx context.Context, traceID string) context.Context {
	return context.WithValue(ctx, traceKey{}, traceID)
}

// FromContext returns the base logger enriched with the trace ID held in the context,
// so log lines on a request path can be correlated across services.
func FromContext(ctx context.Context, base *slog.Logger) *slog.Logger {
	traceID, ok := ctx.Value(traceKey{}).(string)
	if !ok {
		return base
	}
	return base.With(slog.String("trace_id", traceID))
}
