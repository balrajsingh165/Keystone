// Demonstrates: GO-001, GO-002, GO-007, CORE-025
// File: internal/address/handler.go

// Package address serves customer address changes over HTTP and keeps the rules in its service.
package address

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"log/slog"
	"net/http"

	"github.com/go-chi/chi/v5"
)

const maxBodyBytes = 4 << 10

// Updater is the one service call the handler needs, declared here where it is used.
type Updater interface {
	UpdateAddress(ctx context.Context, customerRef string, change Change) (View, error)
}

// Handler turns HTTP requests into service calls and service errors into status codes.
type Handler struct {
	service Updater
	logger  *slog.Logger
}

// NewHandler takes the service and the shared slog logger, so nothing is read from globals.
func NewHandler(service Updater, logger *slog.Logger) *Handler {
	return &Handler{service: service, logger: logger}
}

// UpdateAddress lets a customer correct their postal address without visiting a branch.
func (handler *Handler) UpdateAddress(writer http.ResponseWriter, request *http.Request) {
	customerRef := chi.URLParam(request, "customerRef")
	view, err := handler.update(request.Context(), writer, request, customerRef)
	if err != nil {
		handler.fail(request.Context(), writer, customerRef, err)
		return
	}
	writer.Header().Set("Content-Type", "application/json")
	if err := json.NewEncoder(writer).Encode(view); err != nil {
		handler.logger.ErrorContext(request.Context(), "address response not written", "customerRef", customerRef, "error", err)
	}
}

// update decodes a size-limited body, validates it and calls the service, wrapping every error.
func (handler *Handler) update(ctx context.Context, writer http.ResponseWriter, request *http.Request, customerRef string) (View, error) {
	var change Change
	decoder := json.NewDecoder(http.MaxBytesReader(writer, request.Body, maxBodyBytes))
	decoder.DisallowUnknownFields()
	if err := decoder.Decode(&change); err != nil {
		return View{}, fmt.Errorf("decode address change: %w", errors.Join(ErrInvalidRequest, err))
	}
	if err := change.Validate(); err != nil {
		return View{}, fmt.Errorf("validate address change: %w", err)
	}
	view, err := handler.service.UpdateAddress(ctx, customerRef, change)
	if err != nil {
		return View{}, fmt.Errorf("update address: %w", err)
	}
	return view, nil
}

// fail maps an error to a status and logs it with the trace ID the shared logger takes from ctx.
func (handler *Handler) fail(ctx context.Context, writer http.ResponseWriter, customerRef string, err error) {
	status := http.StatusInternalServerError
	if errors.Is(err, ErrInvalidRequest) {
		status = http.StatusBadRequest
	} else if errors.Is(err, ErrCustomerNotFound) {
		status = http.StatusNotFound
	}
	handler.logger.WarnContext(ctx, "address update failed", "customerRef", customerRef, "status", status, "error", err)
	http.Error(writer, http.StatusText(status), status)
}
