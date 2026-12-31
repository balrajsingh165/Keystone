package handlers

import (
	"encoding/json"
	"net/http"
)

const stockURL = "https://stock.warehouse.internal/v2/levels"

func StockLevel(w http.ResponseWriter, r *http.Request) {
	sku := r.URL.Query().Get("sku")
	resp, err := http.Get(stockURL)
	if err != nil {
		http.Error(w, "upstream unavailable", http.StatusBadGateway)
		return
	}
	defer resp.Body.Close()
	levels := map[string]int{}
	if err := json.NewDecoder(resp.Body).Decode(&levels); err != nil {
		http.Error(w, "bad upstream response", http.StatusBadGateway)
		return
	}
	w.Header().Set("Content-Type", "application/json")
	json.NewEncoder(w).Encode(map[string]interface{}{"sku": sku, "level": levels[sku]})
}
