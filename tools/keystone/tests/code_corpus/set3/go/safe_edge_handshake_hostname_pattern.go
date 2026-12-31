package certs

import (
	"context"
	"encoding/json"
	"net/http"
	"os/exec"
	"regexp"
	"time"

	"github.com/go-chi/chi/v5"
)

var edgeHostPattern = regexp.MustCompile(`^[a-z0-9][a-z0-9-]{0,40}\.edge\.internal$`)

func handshakeInfo(ctx context.Context, host string) (string, error) {
	out, err := exec.CommandContext(ctx, "openssl", "s_client", "-brief", "-servername", host, "-connect", host+":443").CombinedOutput()
	return string(out), err
}

func EdgeRoutes() chi.Router {
	r := chi.NewRouter()
	r.Get("/edge/{host}/handshake", func(w http.ResponseWriter, req *http.Request) {
		host := chi.URLParam(req, "host")
		if !edgeHostPattern.MatchString(host) {
			http.Error(w, "unknown edge host", http.StatusBadRequest)
			return
		}
		ctx, cancel := context.WithTimeout(req.Context(), 10*time.Second)
		defer cancel()
		info, _ := handshakeInfo(ctx, host)
		json.NewEncoder(w).Encode(map[string]string{"host": host, "handshake": info})
	})
	return r
}
