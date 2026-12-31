package i18n

import (
	"io"
	"net/http"
	"os"
	"path/filepath"

	"github.com/go-chi/chi/v5"
)

var overridesDir = "/etc/portal/i18n/overrides"

func Routes() chi.Router {
	r := chi.NewRouter()
	r.Put("/admin/translations", saveOverride)
	return r
}

func saveOverride(w http.ResponseWriter, r *http.Request) {
	locale := r.URL.Query().Get("locale")
	body, err := io.ReadAll(http.MaxBytesReader(w, r.Body, 1<<20))
	if err != nil || locale == "" {
		http.Error(w, "bad request", http.StatusBadRequest)
		return
	}
	dst := filepath.Join(overridesDir, locale)
	if err := os.WriteFile(dst, body, 0o644); err != nil {
		http.Error(w, "could not store override", http.StatusInternalServerError)
		return
	}
	w.WriteHeader(http.StatusNoContent)
}
