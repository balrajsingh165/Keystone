package auth

import (
	"net/http"
	"time"
)

type MagicLinkHandler struct {
	Tokens   TokenStore
	Sessions SessionIssuer
}

func (h *MagicLinkHandler) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	q := r.URL.Query()
	account, err := h.Tokens.Consume(r.Context(), q.Get("token"))
	if err != nil {
		http.Error(w, "this link has expired", http.StatusGone)
		return
	}

	http.SetCookie(w, &http.Cookie{
		Name: "sid", Value: h.Sessions.Issue(account), Path: "/",
		HttpOnly: true, Secure: true, Expires: time.Now().Add(12 * time.Hour),
	})

	landing := q.Get("then")
	if landing == "" {
		landing = "/inbox"
	}
	w.Header().Set("Location", landing)
	w.WriteHeader(http.StatusSeeOther)
}
