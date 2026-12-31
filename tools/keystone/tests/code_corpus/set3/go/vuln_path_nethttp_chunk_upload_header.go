package uploads

import (
	"fmt"
	"io"
	"net/http"
	"os"
	"path/filepath"
)

type ChunkServer struct {
	StagingDir string
	MaxBytes   int64
}

func (s *ChunkServer) PutChunk(w http.ResponseWriter, r *http.Request) {
	fileName := r.Header.Get("X-Upload-Filename")
	if fileName == "" {
		http.Error(w, "missing X-Upload-Filename header", http.StatusBadRequest)
		return
	}
	dest := filepath.Join(s.StagingDir, fileName)
	out, err := os.OpenFile(dest, os.O_CREATE|os.O_WRONLY|os.O_APPEND, 0o640)
	if err != nil {
		http.Error(w, "cannot stage chunk", http.StatusInternalServerError)
		return
	}
	defer out.Close()
	written, err := io.Copy(out, http.MaxBytesReader(w, r.Body, s.MaxBytes))
	if err != nil {
		http.Error(w, "chunk too large or interrupted", http.StatusRequestEntityTooLarge)
		return
	}
	fmt.Fprintf(w, `{"bytes":%d}`, written)
}
