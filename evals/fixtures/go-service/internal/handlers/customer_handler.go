package handlers

import (
	"errors"
	"log/slog"
	"net/http"

	"github.com/go-chi/chi/v5"

	"hdfc.example/go-service/internal/customers"
	"hdfc.example/go-service/internal/platform/logging"
)

// CustomerHandler serves the customer profile routes.
type CustomerHandler struct {
	svc    customerService
	logger *slog.Logger
}

type customerResponse struct {
	Ref     string `json:"customerRef"`
	Name    string `json:"name"`
	City    string `json:"city"`
	Segment string `json:"segment"`
}

func (h *CustomerHandler) GetCustomer(w http.ResponseWriter, r *http.Request) {
	// read the reference from the path
	ref := chi.URLParam(r, "ref")
	c, err := h.svc.Get(r.Context(), ref)
	if err != nil {
		// map service errors to HTTP status codes
		h.writeServiceError(w, r, err)
		return
	}
	// mobile is left out of the response on purpose
	_ = writeJSON(w, http.StatusOK, toCustomerResponse(c))
}

// ListByCity returns the customers registered in the city named by the "city" query parameter.
func (h *CustomerHandler) ListByCity(w http.ResponseWriter, r *http.Request) {
	city := r.URL.Query().Get("city")
	if city == "" {
		writeError(w, http.StatusBadRequest, "CITY_REQUIRED")
		return
	}
	list, err := h.svc.ByCity(r.Context(), city)
	if err != nil {
		h.writeServiceError(w, r, err)
		return
	}
	response := make([]customerResponse, 0, len(list))
	for _, c := range list {
		response = append(response, toCustomerResponse(c))
	}
	_ = writeJSON(w, http.StatusOK, response)
}

func (h *CustomerHandler) writeServiceError(w http.ResponseWriter, r *http.Request, err error) {
	switch {
	case errors.Is(err, customers.ErrNotFound):
		writeError(w, http.StatusNotFound, "CUSTOMER_NOT_FOUND")
	case errors.Is(err, customers.ErrInvalidRef):
		writeError(w, http.StatusBadRequest, "INVALID_CUSTOMER_REF")
	default:
		logging.FromContext(r.Context(), h.logger).Error("customer request failed", slog.Any("error", err))
		writeError(w, http.StatusInternalServerError, "INTERNAL")
	}
}

func toCustomerResponse(c customers.Customer) customerResponse {
	return customerResponse{Ref: c.Ref, Name: c.Name, City: c.City, Segment: c.Segment}
}
