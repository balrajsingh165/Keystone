package contracts

import (
	"io"
	"net/http"
	"os"
)

func DownloadHandler(dir string) (http.HandlerFunc, error) {
	root, err := os.OpenRoot(dir)
	if err != nil {
		return nil, err
	}
	return func(w http.ResponseWriter, r *http.Request) {
		f, err := root.Open(r.URL.Query().Get("file"))
		if err != nil {
			http.NotFound(w, r)
			return
		}
		defer f.Close()
		w.Header().Set("Content-Type", "application/pdf")
		io.Copy(w, f)
	}, nil
}
