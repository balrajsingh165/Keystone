// Demonstrates: GO-004, CORE-010, CORE-029
// File: internal/payment/repository.go

// Package payment reads payment history for statements, with bound parameters and bounded pages.
package payment

import (
	"context"
	"database/sql"
	"errors"
	"fmt"
	"time"

	"example.com/customer-service/internal/platform/fault"
	"example.com/customer-service/internal/platform/money"
)

// MaxPageSize caps one page so no read loads an unbounded result; ErrInvalidPage rejects bad requests.
const (
	MaxPageSize                = 100
	ErrInvalidPage fault.Const = "payment: customerRef is empty or page size is out of range"
	queryTimeout               = 3 * time.Second
	statementQuery             = `SELECT payment_ref, amount_minor, currency, created_at FROM payments
WHERE customer_ref = $1 AND created_at < $2 ORDER BY created_at DESC LIMIT $3`
)

// Payment is one statement line; the amount is the shared money type, never a float.
type Payment struct {
	PaymentRef string
	Amount     money.Amount
	CreatedAt  time.Time
}

// Repository owns every payment query, so callers never write SQL.
type Repository struct{ database *sql.DB }

// NewRepository wraps the shared connection pool.
func NewRepository(database *sql.DB) *Repository {
	return &Repository{database: database}
}

// StatementPage returns up to size payments older than before, newest first; pass the last
// CreatedAt back as before to read the next page.
func (repository *Repository) StatementPage(ctx context.Context, customerRef string, before time.Time, size int) ([]Payment, error) {
	if customerRef == "" || size < 1 || size > MaxPageSize {
		return nil, ErrInvalidPage
	}
	queryCtx, cancel := context.WithTimeout(ctx, queryTimeout)
	defer cancel()
	rows, err := repository.database.QueryContext(queryCtx, statementQuery, customerRef, before, size)
	if err != nil {
		return nil, fmt.Errorf("query statement page: %w", err)
	}
	payments, scanErr := scanPayments(rows, size)
	return payments, errors.Join(scanErr, rows.Close())
}

// scanPayments reads at most size rows, so even a wrong LIMIT cannot grow the slice past one page.
func scanPayments(rows *sql.Rows, size int) ([]Payment, error) {
	payments := make([]Payment, 0, size)
	for len(payments) < size && rows.Next() {
		var payment Payment
		var minorUnits int64
		var currency string
		if err := rows.Scan(&payment.PaymentRef, &minorUnits, &currency, &payment.CreatedAt); err != nil {
			return nil, fmt.Errorf("scan payment: %w", err)
		}
		amount, err := money.FromMinorUnits(minorUnits, currency)
		if err != nil {
			return nil, fmt.Errorf("payment %s amount: %w", payment.PaymentRef, err)
		}
		payment.Amount = amount
		payments = append(payments, payment)
	}
	if err := rows.Err(); err != nil {
		return nil, fmt.Errorf("read statement rows: %w", err)
	}
	return payments, nil
}
