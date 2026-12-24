package handlers

import (
	"context"
	"errors"
	"io"
	"log/slog"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"

	"hdfc.example/go-service/internal/customers"
	"hdfc.example/go-service/internal/payments"
)

type fakeCustomers struct {
	customer customers.Customer
	err      error
}

func (f fakeCustomers) Get(_ context.Context, _ string) (customers.Customer, error) {
	return f.customer, f.err
}

func (f fakeCustomers) ByCity(_ context.Context, _ string) ([]customers.Customer, error) {
	return []customers.Customer{f.customer}, f.err
}

type unusedPayments struct{}

func (unusedPayments) Submit(_ context.Context, _ payments.Payment) (string, error) {
	return "", errors.New("not used")
}

func TestGetCustomer(t *testing.T) {
	sample := customers.Customer{Ref: "CUST-0001", Name: "Test Customer One", City: "Pune", Segment: "RETAIL", Mobile: "MOBILE-REDACTED"}
	tests := []struct {
		name       string
		service    fakeCustomers
		wantStatus int
		wantBody   string
	}{
		{name: "found", service: fakeCustomers{customer: sample}, wantStatus: http.StatusOK, wantBody: `"customerRef":"CUST-0001"`},
		{name: "not found", service: fakeCustomers{err: customers.ErrNotFound}, wantStatus: http.StatusNotFound, wantBody: "CUSTOMER_NOT_FOUND"},
		{name: "invalid ref", service: fakeCustomers{err: customers.ErrInvalidRef}, wantStatus: http.StatusBadRequest, wantBody: "INVALID_CUSTOMER_REF"},
		{name: "store down", service: fakeCustomers{err: errors.New("connection refused")}, wantStatus: http.StatusInternalServerError, wantBody: "INTERNAL"},
	}
	logger := slog.New(slog.NewTextHandler(io.Discard, nil))
	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			router := NewRouter(tc.service, unusedPayments{}, logger)
			recorder := httptest.NewRecorder()
			router.ServeHTTP(recorder, httptest.NewRequest(http.MethodGet, "/customers/CUST-0001", nil))
			if recorder.Code != tc.wantStatus {
				t.Fatalf("status = %d, want %d", recorder.Code, tc.wantStatus)
			}
			if !strings.Contains(recorder.Body.String(), tc.wantBody) {
				t.Fatalf("body %q does not contain %q", recorder.Body.String(), tc.wantBody)
			}
			if strings.Contains(recorder.Body.String(), "MOBILE") {
				t.Fatal("response exposes the mobile field")
			}
		})
	}
}
