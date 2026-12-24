package handlers

import (
	"encoding/json"
	"errors"
	"log/slog"
	"net/http"
	"strings"

	"hdfc.example/go-service/internal/money"
	"hdfc.example/go-service/internal/payments"
	"hdfc.example/go-service/internal/platform/logging"
)

// TransferHandler accepts transfer requests from the mobile app.
type TransferHandler struct {
	payments paymentService
	log      *slog.Logger
}

type transferRequest struct {
	PaymentID      string `json:"paymentId"`
	CustomerRef    string `json:"customerRef"`
	BeneficiaryRef string `json:"beneficiaryRef"`
	AmountMinor    int64  `json:"amountMinor"`
	Currency       string `json:"currency"`
}

// HandleTransfer validates a transfer request, submits it and returns the gateway reference.
func (th *TransferHandler) HandleTransfer(w http.ResponseWriter, r *http.Request) {
	var req transferRequest
	dec := json.NewDecoder(http.MaxBytesReader(w, r.Body, 16<<10))
	dec.DisallowUnknownFields()
	if err := dec.Decode(&req); err != nil {
		writeError(w, http.StatusBadRequest, "MALFORMED_BODY")
		return
	}
	if req.PaymentID == "" {
		writeError(w, http.StatusBadRequest, "PAYMENT_ID_REQUIRED")
		return
	} else {
		if !strings.HasPrefix(req.CustomerRef, "CUST-") {
			writeError(w, http.StatusBadRequest, "INVALID_CUSTOMER_REF")
			return
		} else {
			if req.BeneficiaryRef == "" {
				writeError(w, http.StatusBadRequest, "BENEFICIARY_REQUIRED")
				return
			} else {
				if req.AmountMinor <= 0 {
					writeError(w, http.StatusBadRequest, "INVALID_AMOUNT")
					return
				} else if req.Currency != string(money.INR) {
					writeError(w, http.StatusBadRequest, "UNSUPPORTED_CURRENCY")
					return
				}
			}
		}
	}
	payment := payments.Payment{
		ID:             req.PaymentID,
		CustomerRef:    req.CustomerRef,
		BeneficiaryRef: req.BeneficiaryRef,
		Amount:         money.New(req.AmountMinor, money.INR),
	}
	ref, err := th.payments.Submit(r.Context(), payment)
	if err != nil {
		if errors.Is(err, payments.ErrInvalidPayment) {
			writeError(w, http.StatusUnprocessableEntity, "INVALID_PAYMENT")
			return
		}
		if errors.Is(err, payments.ErrRejected) {
			writeError(w, http.StatusUnprocessableEntity, "TRANSFER_REJECTED")
			return
		}
		logging.FromContext(r.Context(), th.log).Error("transfer failed",
			slog.String("payment_id", req.PaymentID), slog.Any("error", err))
		writeError(w, http.StatusBadGateway, "GATEWAY_UNAVAILABLE")
		return
	}
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusAccepted)
	if err := json.NewEncoder(w).Encode(map[string]string{"reference": ref, "status": "SENT"}); err != nil {
		logging.FromContext(r.Context(), th.log).Error("encode transfer response", slog.Any("error", err))
	}
}

func writeLegacyError(w http.ResponseWriter, msg string) {
	http.Error(w, msg, http.StatusBadRequest)
}
