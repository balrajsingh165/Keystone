// Package httpclient provides the shared outbound HTTP client. It exists so every call to
// another system has a timeout, a bounded retry policy and a bounded response size.
package httpclient

import (
	"bytes"
	"context"
	"errors"
	"fmt"
	"io"
	"net/http"
	"time"
)

const maxBodyBytes = 1 << 20

// ErrUpstream reports that the upstream system kept failing after the allowed attempts.
var ErrUpstream = errors.New("httpclient: upstream call failed")

// Config holds the timeout and retry limits for one upstream dependency.
type Config struct {
	Timeout     time.Duration
	MaxAttempts int
	Backoff     time.Duration
}

// Client wraps net/http with the timeout and retry limits from Config.
type Client struct {
	http   *http.Client
	config Config
}

// New builds a Client for one upstream and rejects a configuration without limits.
func New(config Config) (*Client, error) {
	if config.Timeout <= 0 || config.MaxAttempts <= 0 || config.MaxAttempts > 5 {
		return nil, errors.New("httpclient: timeout must be positive and attempts between 1 and 5")
	}
	return &Client{http: &http.Client{Timeout: config.Timeout}, config: config}, nil
}

// Get performs a GET and returns the response body, retrying as described on Do.
func (c *Client) Get(ctx context.Context, url string) ([]byte, error) {
	return c.Do(ctx, http.MethodGet, url, nil)
}

// Post sends a JSON body and returns the response body, retrying as described on Do.
func (c *Client) Post(ctx context.Context, url string, body []byte) ([]byte, error) {
	return c.Do(ctx, http.MethodPost, url, body)
}

// Do sends one request, retrying 5xx responses and transport errors up to MaxAttempts
// with a fixed backoff, and stops early when the context ends.
func (c *Client) Do(ctx context.Context, method, url string, body []byte) ([]byte, error) {
	var lastErr error
	for attempt := 1; attempt <= c.config.MaxAttempts; attempt++ {
		respBody, retryable, err := c.doOnce(ctx, method, url, body)
		if err == nil {
			return respBody, nil
		}
		lastErr = err
		if !retryable || attempt == c.config.MaxAttempts {
			break
		}
		select {
		case <-ctx.Done():
			return nil, fmt.Errorf("httpclient: waiting to retry: %w", ctx.Err())
		case <-time.After(c.config.Backoff):
		}
	}
	return nil, fmt.Errorf("%w: %w", ErrUpstream, lastErr)
}

func (c *Client) doOnce(ctx context.Context, method, url string, body []byte) ([]byte, bool, error) {
	req, err := http.NewRequestWithContext(ctx, method, url, bytes.NewReader(body))
	if err != nil {
		return nil, false, fmt.Errorf("httpclient: build request: %w", err)
	}
	req.Header.Set("Content-Type", "application/json")
	resp, err := c.http.Do(req)
	if err != nil {
		return nil, true, fmt.Errorf("httpclient: send: %w", err)
	}
	respBody, readErr := io.ReadAll(io.LimitReader(resp.Body, maxBodyBytes))
	closeErr := resp.Body.Close()
	if readErr != nil {
		return nil, true, fmt.Errorf("httpclient: read body: %w", readErr)
	}
	if closeErr != nil {
		return nil, false, fmt.Errorf("httpclient: close body: %w", closeErr)
	}
	if resp.StatusCode >= http.StatusInternalServerError {
		return nil, true, fmt.Errorf("httpclient: status %d", resp.StatusCode)
	}
	if resp.StatusCode >= http.StatusBadRequest {
		return nil, false, fmt.Errorf("httpclient: status %d", resp.StatusCode)
	}
	return respBody, false, nil
}
