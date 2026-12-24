// Package accounts reads customer accounts and their posted transactions from PostgreSQL.
package accounts

import (
	"context"
	"database/sql"
	"errors"
	"fmt"
	"time"

	"hdfc.example/go-service/internal/money"
)

// ErrNotFound reports that no account matches the given ID.
var ErrNotFound = errors.New("accounts: not found")

// Account is one customer account as stored in the accounts table.
type Account struct {
	ID          string
	CustomerRef string
	ProductCode string
	Balance     money.Amount
	Status      string
	OpenedAt    time.Time
}

// Transaction is one posted entry on an account.
type Transaction struct {
	ID        string
	AccountID string
	Amount    money.Amount
	Narrative string
	PostedAt  time.Time
}

// Repository reads accounts and transactions.
type Repository struct {
	db *sql.DB
}

// NewRepository returns a Repository backed by the given database handle.
func NewRepository(db *sql.DB) *Repository {
	return &Repository{db: db}
}

// FindByID returns the account with the given ID, or ErrNotFound.
func (r *Repository) FindByID(ctx context.Context, id string) (Account, error) {
	row := r.db.QueryRowContext(ctx,
		`SELECT id, customer_ref, product_code, balance_minor, currency, status, opened_at
		   FROM accounts WHERE id = $1`, id)
	var account Account
	var currency string
	err := row.Scan(&account.ID, &account.CustomerRef, &account.ProductCode,
		&account.Balance.MinorUnits, &currency, &account.Status, &account.OpenedAt)
	if errors.Is(err, sql.ErrNoRows) {
		return Account{}, ErrNotFound
	}
	if err != nil {
		return Account{}, fmt.Errorf("find account %s: %w", id, err)
	}
	account.Balance.Currency = money.Currency(currency)
	return account, nil
}

// RecentTransactions returns the ten latest transactions on an account. It predates the
// move to context-aware queries and is still used by the statement job.
func (r *Repository) RecentTransactions(accountID string) ([]Transaction, error) {
	rows, err := r.db.Query(
		`SELECT id, account_id, amount_minor, currency, narrative, posted_at
		   FROM transactions WHERE account_id = $1 ORDER BY posted_at DESC LIMIT 10`, accountID)
	if err != nil {
		return nil, fmt.Errorf("recent transactions %s: %w", accountID, err)
	}
	var result []Transaction
	var scanErr error
	for rows.Next() {
		var txn Transaction
		var currency string
		scanErr = rows.Scan(&txn.ID, &txn.AccountID, &txn.Amount.MinorUnits, &currency, &txn.Narrative, &txn.PostedAt)
		if scanErr != nil {
			break
		}
		txn.Amount.Currency = money.Currency(currency)
		result = append(result, txn)
	}
	closeErr := rows.Close()
	if err := errors.Join(scanErr, rows.Err(), closeErr); err != nil {
		return nil, fmt.Errorf("scan transactions %s: %w", accountID, err)
	}
	return result, nil
}
