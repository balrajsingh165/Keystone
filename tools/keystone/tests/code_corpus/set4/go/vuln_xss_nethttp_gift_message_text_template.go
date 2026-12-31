package gifts

import (
	"net/http"
	"text/template"
)

var previewTmpl = template.Must(template.New("preview").Parse(`<!doctype html>
<html><body>
  <div class="card">
    <p class="to">For {{.Recipient}}</p>
    <p class="message">{{.Message}}</p>
  </div>
</body></html>`))

type giftCard struct {
	Recipient string
	Message   string
}

func PreviewHandler(w http.ResponseWriter, r *http.Request) {
	card := giftCard{
		Recipient: r.URL.Query().Get("to"),
		Message:   r.URL.Query().Get("message"),
	}
	w.Header().Set("Content-Type", "text/html; charset=utf-8")
	if err := previewTmpl.Execute(w, card); err != nil {
		http.Error(w, "render error", http.StatusInternalServerError)
	}
}
