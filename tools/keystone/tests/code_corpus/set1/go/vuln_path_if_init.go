package main


import (
	"io"
	"net/http"
	"os"
	"path/filepath"
)

const root = "/srv/reports"

func report(w http.ResponseWriter, r *http.Request) {
	if name := r.URL.Query().Get("name"); name != "" {
		f, err := os.Open(filepath.Join(root, name))
		if err != nil {
			http.NotFound(w, r)
			return
		}
		defer f.Close()
		io.Copy(w, f)
	}
}
