// Package customers reads and serves customer profiles. Customers are identified by
// their internal customerRef, never by a government identifier.
package customers

import "errors"

// ErrNotFound reports that no customer matches the given reference.
var ErrNotFound = errors.New("customers: not found")

// ErrInvalidRef reports a customer reference that is empty or malformed.
var ErrInvalidRef = errors.New("customers: invalid customer reference")

// Customer is a customer profile. Mobile holds a contact number and must never be logged;
// fixture data always uses the value "MOBILE-REDACTED".
type Customer struct {
	Ref     string
	Name    string
	City    string
	Segment string
	Mobile  string
}
