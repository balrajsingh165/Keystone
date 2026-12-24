// Command server starts the go-service HTTP API, an evaluation fixture for Keystone.
package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"fmt"
	"log/slog"
	"net/http"
	"os"
	"time"

	_ "github.com/jackc/pgx/v5/stdlib"

	"hdfc.example/go-service/internal/customers"
	"hdfc.example/go-service/internal/handlers"
	"hdfc.example/go-service/internal/payments"
	"hdfc.example/go-service/internal/platform/httpclient"
	"hdfc.example/go-service/internal/platform/logging"
)

func main() {
	logger := logging.New()
	if err := run(logger); err != nil {
		logger.Error("server stopped", slog.Any("error", err))
		os.Exit(1)
	}
}

func run(logger *slog.Logger) error {
	databaseURL := os.Getenv("DATABASE_URL")
	gatewayURL := os.Getenv("PAYMENT_GATEWAY_URL")
	notifyURL := os.Getenv("NOTIFY_URL")
	if databaseURL == "" || gatewayURL == "" || notifyURL == "" {
		return errors.New("DATABASE_URL, PAYMENT_GATEWAY_URL and NOTIFY_URL must be set")
	}
	db, err := sql.Open("pgx", databaseURL)
	if err != nil {
		return fmt.Errorf("open database: %w", err)
	}
	client, err := httpclient.New(httpclient.Config{Timeout: 5 * time.Second, MaxAttempts: 3, Backoff: 500 * time.Millisecond})
	if err != nil {
		return fmt.Errorf("build http client: %w", err)
	}
	customerService := customers.NewService(customers.NewRepository(db))
	notifier := payments.NewNotifier(notificationSender(client, notifyURL), logger)
	paymentService := payments.NewService(payments.NewHTTPGateway(client, gatewayURL), notifier, logger)
	server := &http.Server{
		Addr:              ":8080",
		Handler:           handlers.NewRouter(customerService, paymentService, logger),
		ReadHeaderTimeout: 5 * time.Second,
		ReadTimeout:       10 * time.Second,
		WriteTimeout:      15 * time.Second,
	}
	if err := server.ListenAndServe(); err != nil {
		return fmt.Errorf("listen: %w", err)
	}
	return nil
}

func notificationSender(client *httpclient.Client, url string) payments.SendFunc {
	return func(ctx context.Context, customerRef, message string) error {
		body, err := json.Marshal(map[string]string{"customerRef": customerRef, "message": message})
		if err != nil {
			return fmt.Errorf("encode notification: %w", err)
		}
		if _, err := client.Post(ctx, url, body); err != nil {
			return fmt.Errorf("send notification: %w", err)
		}
		return nil
	}
}
