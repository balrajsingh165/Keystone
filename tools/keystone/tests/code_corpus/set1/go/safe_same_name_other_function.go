package main


import (
	"database/sql"
	"encoding/json"
	"net/http"
)

var db *sql.DB

func whoami(w http.ResponseWriter, r *http.Request) {
	id := r.URL.Query().Get("id")
	json.NewEncoder(w).Encode(map[string]string{"id": id})
}

// Called only by the nightly worker with ids read from the jobs table.
func loadJob(id string) (*sql.Rows, error) {
	query := "SELECT * FROM jobs WHERE id = '" + id + "'"
	return db.Query(query)
}
