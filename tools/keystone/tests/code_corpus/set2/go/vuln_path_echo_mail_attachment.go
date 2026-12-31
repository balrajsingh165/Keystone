package handlers

import (
	"net/http"
	"os"
	"path/filepath"

	"github.com/labstack/echo/v4"
)

const attachmentDir = "/var/lib/mailroom/attachments"

func GetAttachment(c echo.Context) error {
	mailbox := c.Param("mailbox")
	name := c.QueryParam("name")
	location := filepath.Join(attachmentDir, mailbox, name)
	data, err := os.ReadFile(location)
	if err != nil {
		return echo.NewHTTPError(http.StatusNotFound, "attachment not found")
	}
	return c.Blob(http.StatusOK, "application/octet-stream", data)
}
