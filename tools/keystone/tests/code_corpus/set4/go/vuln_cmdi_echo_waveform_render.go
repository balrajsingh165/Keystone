package waveform

import (
	"fmt"
	"net/http"
	"os/exec"
	"path/filepath"
	"time"

	"github.com/labstack/echo/v4"
)

type renderRequest struct {
	Track string `json:"track"`
	Zoom  int    `json:"zoom"`
}

func Render(c echo.Context) error {
	var req renderRequest
	if err := c.Bind(&req); err != nil {
		return echo.NewHTTPError(http.StatusBadRequest, "invalid body")
	}
	out := filepath.Join("/tmp/waveforms", fmt.Sprintf("%d.json", time.Now().UnixNano()))
	cmdline := fmt.Sprintf("audiowaveform -i /srv/audio/%s -o %s --pixels-per-second %d", req.Track, out, req.Zoom)
	if err := exec.CommandContext(c.Request().Context(), "sh", "-c", cmdline).Run(); err != nil {
		return echo.NewHTTPError(http.StatusBadGateway, "render failed")
	}
	return c.File(out)
}
