package handlers

import (
	"html/template"
	"net/http"
)

var searchPage = template.Must(template.New("search").Parse(
	`<html><body><h1>Search: {{.Query}}</h1><p>{{.Count}} results</p></body></html>`))

func SearchSummary(w http.ResponseWriter, r *http.Request) {
	query := r.URL.Query().Get("q")
	data := struct {
		Query string
		Count int
	}{Query: query, Count: countMatches(query)}
	w.Header().Set("Content-Type", "text/html; charset=utf-8")
	if err := searchPage.Execute(w, data); err != nil {
		http.Error(w, "render failed", http.StatusInternalServerError)
	}
}
