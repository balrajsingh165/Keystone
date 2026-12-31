package meta

import (
	"encoding/json"
	"net/http"
	"os/exec"
	"strings"
)

func RevisionHandler(w http.ResponseWriter, r *http.Request) {
	out, err := exec.CommandContext(r.Context(), "git", "-C", "/srv/app/current", "rev-parse", "HEAD").Output()
	if err != nil {
		http.Error(w, "revision unavailable", http.StatusServiceUnavailable)
		return
	}
	rev := strings.TrimSpace(string(out))
	if r.URL.Query().Get("short") == "1" && len(rev) > 8 {
		rev = rev[:8]
	}
	requestedBy := r.Header.Get("X-Requested-By")
	w.Header().Set("Content-Type", "application/json")
	json.NewEncoder(w).Encode(map[string]string{"revision": rev, "requestedBy": requestedBy})
}
