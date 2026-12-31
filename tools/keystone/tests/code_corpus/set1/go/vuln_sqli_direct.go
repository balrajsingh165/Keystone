package main


import (
	"database/sql"
	"net/http"
)

var db *sql.DB

func users(w http.ResponseWriter, r *http.Request) {
	id := r.URL.Query().Get("id")
	query := "SELECT * FROM users WHERE id = " + id
	rows, err := db.Query(query)
	if err != nil {
		http.Error(w, "error", 500)
		return
	}
	defer rows.Close()
}
