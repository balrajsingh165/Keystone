package handlers

import (
	"net/http"
	"os"
	"path/filepath"
	"strings"

	"github.com/labstack/echo/v4"
)

const exportDir = "/var/lib/mailroom/exports"

func GetExport(c echo.Context) error {
	name := c.QueryParam("name")
	location := filepath.Join(exportDir, name)
	if !strings.HasPrefix(location, exportDir+string(os.PathSeparator)) {
		return echo.NewHTTPError(http.StatusBadRequest, "invalid name")
	}
	data, err := os.ReadFile(location)
	if err != nil {
		return echo.NewHTTPError(http.StatusNotFound, "export not found")
	}
	return c.Blob(http.StatusOK, "application/octet-stream", data)
}
