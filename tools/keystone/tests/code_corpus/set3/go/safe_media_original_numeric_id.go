package imageproxy

import (
	"fmt"
	"io"
	"net/http"
	"strconv"
	"time"

	"github.com/labstack/echo/v4"
)

var mediaClient = &http.Client{Timeout: 10 * time.Second}

func Original(c echo.Context) error {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil || id <= 0 {
		return echo.NewHTTPError(http.StatusBadRequest, "id must be a positive number")
	}
	variant := "full"
	if c.QueryParam("thumb") == "1" {
		variant = "thumb"
	}

	target := fmt.Sprintf("https://media.assets.internal/originals/%d?variant=%s", id, variant)
	req, _ := http.NewRequestWithContext(c.Request().Context(), http.MethodGet, target, nil)
	upstream, err := mediaClient.Do(req)
	if err != nil {
		return echo.NewHTTPError(http.StatusBadGateway, "could not load image")
	}
	defer upstream.Body.Close()
	return c.Stream(upstream.StatusCode, upstream.Header.Get("Content-Type"), io.LimitReader(upstream.Body, 8<<20))
}
