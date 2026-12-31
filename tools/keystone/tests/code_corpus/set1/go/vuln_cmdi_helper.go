package main


import (
	"net/http"
	"os/exec"
)

func run(target string) ([]byte, error) {
	return exec.Command("sh", "-c", "ping -c 1 "+target).Output()
}

func ping(w http.ResponseWriter, r *http.Request) {
	out, _ := run(r.FormValue("host"))
	w.Write(out)
}
