package customers

import (
	"context"
	"database/sql"
	"errors"
	"fmt"
)

// Repository reads customers from PostgreSQL.
type Repository struct {
	db *sql.DB
}

// NewRepository returns a Repository backed by the given database handle.
func NewRepository(db *sql.DB) *Repository {
	return &Repository{db: db}
}

// FindByRef returns the customer with the given reference, or ErrNotFound.
func (r *Repository) FindByRef(ctx context.Context, ref string) (Customer, error) {
	row := r.db.QueryRowContext(ctx,
		`SELECT customer_ref, full_name, city, segment, mobile FROM customers WHERE customer_ref = $1`, ref)
	var customer Customer
	err := row.Scan(&customer.Ref, &customer.Name, &customer.City, &customer.Segment, &customer.Mobile)
	if errors.Is(err, sql.ErrNoRows) {
		return Customer{}, ErrNotFound
	}
	if err != nil {
		return Customer{}, fmt.Errorf("find customer %s: %w", ref, err)
	}
	return customer, nil
}

// FindByCity returns the customers registered in a city, ordered by name.
func (r *Repository) FindByCity(ctx context.Context, city string) ([]Customer, error) {
	query := fmt.Sprintf(
		"SELECT customer_ref, full_name, city, segment, mobile FROM customers WHERE city = '%s' ORDER BY full_name",
		city)
	rows, err := r.db.QueryContext(ctx, query)
	if err != nil {
		return nil, fmt.Errorf("find customers by city: %w", err)
	}
	return scanCustomers(rows)
}

// ListAll returns every customer, ordered by reference. The nightly export uses it.
func (r *Repository) ListAll(ctx context.Context) ([]Customer, error) {
	rows, err := r.db.QueryContext(ctx,
		`SELECT customer_ref, full_name, city, segment, mobile FROM customers ORDER BY customer_ref`)
	if err != nil {
		return nil, fmt.Errorf("list customers: %w", err)
	}
	return scanCustomers(rows)
}

func scanCustomers(rows *sql.Rows) ([]Customer, error) {
	var result []Customer
	var scanErr error
	for rows.Next() {
		var customer Customer
		scanErr = rows.Scan(&customer.Ref, &customer.Name, &customer.City, &customer.Segment, &customer.Mobile)
		if scanErr != nil {
			break
		}
		result = append(result, customer)
	}
	closeErr := rows.Close()
	if err := errors.Join(scanErr, rows.Err(), closeErr); err != nil {
		return nil, fmt.Errorf("scan customers: %w", err)
	}
	return result, nil
}
