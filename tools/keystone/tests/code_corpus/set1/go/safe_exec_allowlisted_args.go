package main


import (
	"net/http"
	"os/exec"
	"regexp"
)

var branchPattern = regexp.MustCompile(`^[A-Za-z0-9_/-]{1,64}$`)

func log(w http.ResponseWriter, r *http.Request) {
	branch := r.URL.Query().Get("branch")
	if !branchPattern.MatchString(branch) {
		http.Error(w, "bad branch", 400)
		return
	}
	out, _ := exec.Command("git", "log", "--oneline", "--", branch).Output()
	w.Write(out)
}
