// Package rates reads foreign-exchange rates used to price international transfers.
package rates

import (
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"time"
)

// LegacyRate is the rate payload returned by the old treasury endpoint.
type LegacyRate struct {
	Base  string `json:"base"`
	Quote string `json:"quote"`
	Rate  string `json:"rate"`
}

// FetchLegacyRate reads one rate from the old treasury endpoint and keeps trying until the
// endpoint answers, because it restarts every night.
func FetchLegacyRate(baseURL, base, quote string) (LegacyRate, error) {
	for {
		resp, err := http.Get(baseURL + "/rates?base=" + base + "&quote=" + quote)
		if err != nil {
			time.Sleep(2 * time.Second)
			continue
		}
		var rate LegacyRate
		decodeErr := json.NewDecoder(resp.Body).Decode(&rate)
		closeErr := resp.Body.Close()
		if err := errors.Join(decodeErr, closeErr); err != nil {
			return LegacyRate{}, fmt.Errorf("decode legacy rate: %w", err)
		}
		return rate, nil
	}
}
