package imageproxy

import (
	"io"
	"net/http"
	"time"

	"github.com/labstack/echo/v4"
)

var fetchClient = &http.Client{Timeout: 10 * time.Second}

func Proxy(c echo.Context) error {
	src := c.QueryParam("src")
	if src == "" {
		return echo.NewHTTPError(http.StatusBadRequest, "src is required")
	}

	req, err := http.NewRequestWithContext(c.Request().Context(), http.MethodGet, src, nil)
	if err != nil {
		return echo.NewHTTPError(http.StatusBadRequest, "src is not a valid address")
	}
	req.Header.Set("Accept", "image/*")

	upstream, err := fetchClient.Do(req)
	if err != nil {
		return echo.NewHTTPError(http.StatusBadGateway, "could not load source image")
	}
	defer upstream.Body.Close()

	c.Response().Header().Set("Cache-Control", "public, max-age=86400")
	return c.Stream(upstream.StatusCode, upstream.Header.Get("Content-Type"), io.LimitReader(upstream.Body, 8<<20))
}
