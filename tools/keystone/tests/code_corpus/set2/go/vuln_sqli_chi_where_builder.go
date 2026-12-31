package handlers

import (
	"database/sql"
	"encoding/json"
	"net/http"

	"github.com/go-chi/chi/v5"
)

func buildWhere(tenant, status string) string {
	clause := "tenant_id = '" + tenant + "'"
	if status != "" {
		clause += " AND status = '" + status + "'"
	}
	return clause
}

func ListInvoices(db *sql.DB) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		where := buildWhere(chi.URLParam(r, "tenant"), r.URL.Query().Get("status"))
		rows, err := db.QueryContext(r.Context(), "SELECT id, amount FROM invoices WHERE "+where)
		if err != nil {
			http.Error(w, "query failed", http.StatusInternalServerError)
			return
		}
		defer rows.Close()
		json.NewEncoder(w).Encode(collectInvoices(rows))
	}
}
