package handlers

import (
	"net/http"

	"github.com/go-chi/chi/v5"
)

var supportedLanguages = map[string]bool{"en": true, "de": true, "fr": true}

func SwitchLanguage(w http.ResponseWriter, r *http.Request) {
	lang := chi.URLParam(r, "lang")
	if supportedLanguages[lang] {
		http.SetCookie(w, &http.Cookie{Name: "lang", Value: lang, Path: "/"})
	}
	back := r.URL.Query().Get("back")
	if back == "" {
		back = "/"
	}
	http.Redirect(w, r, back, http.StatusSeeOther)
}
