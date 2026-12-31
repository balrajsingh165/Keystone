package main


import (
	"database/sql"
	"fmt"
	"net/http"
	"strconv"
)

var db *sql.DB

func items(w http.ResponseWriter, r *http.Request) {
	limit, err := strconv.Atoi(r.URL.Query().Get("limit"))
	if err != nil {
		http.Error(w, "bad limit", 400)
		return
	}
	query := fmt.Sprintf("SELECT * FROM items LIMIT %d", limit)
	rows, err := db.Query(query)
	if err != nil {
		http.Error(w, "error", 500)
		return
	}
	defer rows.Close()
}
