package handlers

import (
	"context"
	"net"
	"net/http"
	"os/exec"
	"time"

	"github.com/go-chi/chi/v5"
)

func PingHost(w http.ResponseWriter, r *http.Request) {
	ip := net.ParseIP(chi.URLParam(r, "addr"))
	if ip == nil {
		http.Error(w, "addr must be an IP address", http.StatusBadRequest)
		return
	}
	ctx, cancel := context.WithTimeout(r.Context(), 5*time.Second)
	defer cancel()
	out, err := exec.CommandContext(ctx, "ping", "-c", "1", "-W", "2", ip.String()).CombinedOutput()
	if err != nil {
		http.Error(w, "host unreachable", http.StatusBadGateway)
		return
	}
	w.Header().Set("Content-Type", "text/plain; charset=utf-8")
	w.Write(out)
}
