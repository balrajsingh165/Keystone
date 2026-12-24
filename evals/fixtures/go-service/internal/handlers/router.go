// Package handlers exposes the service's HTTP API with chi. Handlers decode and validate
// the request, call a service and encode the response.
package handlers

import (
	"context"
	"encoding/json"
	"log/slog"
	"net/http"

	"github.com/go-chi/chi/v5"

	"hdfc.example/go-service/internal/customers"
	"hdfc.example/go-service/internal/payments"
	"hdfc.example/go-service/internal/platform/logging"
)

type customerService interface {
	Get(ctx context.Context, ref string) (customers.Customer, error)
	ByCity(ctx context.Context, city string) ([]customers.Customer, error)
}

type paymentService interface {
	Submit(ctx context.Context, payment payments.Payment) (string, error)
}

type errorBody struct {
	Error string `json:"error"`
}

// NewRouter wires every route of the service and the trace middleware.
func NewRouter(customerSvc customerService, paymentSvc paymentService, logger *slog.Logger) http.Handler {
	router := chi.NewRouter()
	router.Use(traceMiddleware)
	customerHandler := &CustomerHandler{svc: customerSvc, logger: logger}
	transferHandler := &TransferHandler{payments: paymentSvc, log: logger}
	router.Get("/customers/{ref}", customerHandler.GetCustomer)
	router.Get("/customers", customerHandler.ListByCity)
	router.Post("/transfers", transferHandler.HandleTransfer)
	return router
}

func traceMiddleware(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		ctx := logging.WithTraceID(r.Context(), r.Header.Get("traceparent"))
		next.ServeHTTP(w, r.WithContext(ctx))
	})
}

func writeJSON(w http.ResponseWriter, status int, body any) error {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	return json.NewEncoder(w).Encode(body)
}

func writeError(w http.ResponseWriter, status int, code string) {
	_ = writeJSON(w, status, errorBody{Error: code})
}
