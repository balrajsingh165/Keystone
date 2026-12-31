package telemetry

import (
	"encoding/json"
	"net/http"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgxpool"
)

type Reading struct {
	At    string  `json:"at"`
	Value float64 `json:"value"`
}

type Store struct{ pool *pgxpool.Pool }

func (s *Store) readingsBySerial(r *http.Request, serial, limit string) ([]Reading, error) {
	q := "SELECT recorded_at::text, value FROM readings WHERE device_serial = '" + serial + "' ORDER BY recorded_at DESC LIMIT " + limit
	rows, err := s.pool.Query(r.Context(), q)
	if err != nil {
		return nil, err
	}
	return pgx.CollectRows(rows, pgx.RowToStructByPos[Reading])
}

func (s *Store) HandleReadings(w http.ResponseWriter, r *http.Request) {
	params := r.URL.Query()
	readings, err := s.readingsBySerial(r, params.Get("serial"), params.Get("limit"))
	if err != nil {
		http.Error(w, "query failed", http.StatusInternalServerError)
		return
	}
	json.NewEncoder(w).Encode(readings)
}
