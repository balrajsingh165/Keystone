package main


import (
	"net/http"
	"os"
	"path/filepath"
)

const uploadDir = "/srv/uploads"

func download(w http.ResponseWriter, r *http.Request) {
	name := r.URL.Query().Get("file")
	data, err := os.ReadFile(
		filepath.Join(uploadDir, name),
	)
	if err != nil {
		http.NotFound(w, r)
		return
	}
	w.Write(data)
}
