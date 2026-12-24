package customers

import (
	"context"
	"fmt"
	"strings"
)

type store interface {
	FindByRef(ctx context.Context, ref string) (Customer, error)
	FindByCity(ctx context.Context, city string) ([]Customer, error)
}

// Service holds the customer business rules between the HTTP handlers and the repository.
type Service struct {
	store store
}

// NewService returns a Service that reads customers from the given store.
func NewService(store store) *Service {
	return &Service{store: store}
}

// Get returns one customer by reference after checking the reference format.
func (s *Service) Get(ctx context.Context, ref string) (Customer, error) {
	if !strings.HasPrefix(ref, "CUST-") {
		return Customer{}, ErrInvalidRef
	}
	customer, err := s.store.FindByRef(ctx, ref)
	if err != nil {
		return Customer{}, fmt.Errorf("get customer: %w", err)
	}
	return customer, nil
}

// ByCity returns the customers registered in the given city.
func (s *Service) ByCity(ctx context.Context, city string) ([]Customer, error) {
	customers, err := s.store.FindByCity(ctx, strings.TrimSpace(city))
	if err != nil {
		return nil, fmt.Errorf("customers by city: %w", err)
	}
	return customers, nil
}
