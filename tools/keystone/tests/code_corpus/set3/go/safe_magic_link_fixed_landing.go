package auth

import (
	"net/http"
	"time"
)

type DeviceLinkHandler struct {
	Tokens   TokenStore
	Sessions SessionIssuer
	Devices  DeviceRegistry
}

func (h *DeviceLinkHandler) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	q := r.URL.Query()
	account, err := h.Tokens.Consume(r.Context(), q.Get("token"))
	if err != nil {
		http.Error(w, "this link has expired", http.StatusGone)
		return
	}
	if label := q.Get("device"); label != "" {
		h.Devices.Remember(r.Context(), account, label)
	}

	http.SetCookie(w, &http.Cookie{
		Name: "sid", Value: h.Sessions.Issue(account), Path: "/",
		HttpOnly: true, Secure: true, Expires: time.Now().Add(12 * time.Hour),
	})
	w.Header().Set("Location", "/inbox")
	w.WriteHeader(http.StatusSeeOther)
}
