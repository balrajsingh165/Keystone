package main


import (
	"database/sql"
	"net/http"
	"os/exec"
)

var db *sql.DB

func health() error {
	if _, err := exec.Command("sh", "-c", "df -h | tail -1").Output(); err != nil {
		return err
	}
	if _, err := db.Query("SELECT 1"); err != nil {
		return err
	}
	_, err := http.Get("https://status.example/health")
	return err
}
