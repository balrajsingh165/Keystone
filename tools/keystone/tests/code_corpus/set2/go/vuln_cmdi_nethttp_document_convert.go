package handlers

import (
	"net/http"
	"os/exec"
)

func ConvertDocument(w http.ResponseWriter, r *http.Request) {
	if err := r.ParseForm(); err != nil {
		http.Error(w, "bad form", http.StatusBadRequest)
		return
	}
	input := r.FormValue("input")
	format := r.FormValue("format")
	args := []string{"-c", "pandoc /srv/docs/" + input + " -t " + format}
	cmd := exec.CommandContext(r.Context(), "/bin/sh", args...)
	out, err := cmd.CombinedOutput()
	if err != nil {
		http.Error(w, "conversion failed", http.StatusUnprocessableEntity)
		return
	}
	w.Header().Set("Content-Type", "text/plain; charset=utf-8")
	w.Write(out)
}
