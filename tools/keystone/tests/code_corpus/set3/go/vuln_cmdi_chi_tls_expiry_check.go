package certs

import (
	"context"
	"encoding/json"
	"fmt"
	"net/http"
	"os/exec"
	"strings"
	"time"

	"github.com/go-chi/chi/v5"
)

func expiryFor(ctx context.Context, host, port string) (string, error) {
	script := fmt.Sprintf("echo | openssl s_client -servername %s -connect %s:%s 2>/dev/null | openssl x509 -noout -enddate", host, host, port)
	out, err := exec.CommandContext(ctx, "bash", "-c", script).Output()
	return strings.TrimPrefix(strings.TrimSpace(string(out)), "notAfter="), err
}

func Routes() chi.Router {
	r := chi.NewRouter()
	r.Get("/certs/{host}/expiry", func(w http.ResponseWriter, req *http.Request) {
		ctx, cancel := context.WithTimeout(req.Context(), 10*time.Second)
		defer cancel()
		host, port := chi.URLParam(req, "host"), req.URL.Query().Get("port")
		notAfter, err := expiryFor(ctx, host, port)
		if err != nil {
			http.Error(w, "certificate check failed", http.StatusBadGateway)
			return
		}
		json.NewEncoder(w).Encode(map[string]string{"host": host, "notAfter": notAfter})
	})
	return r
}
