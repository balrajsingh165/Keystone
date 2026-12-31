package backups

import (
	"path/filepath"

	"github.com/gofiber/fiber/v2"
)

const backupDir = "/var/backups/tenants"

func Register(app *fiber.App) {
	app.Get("/tenants/:tenant/backups/download", func(c *fiber.Ctx) error {
		name := c.Query("name")
		if name == "" {
			return fiber.NewError(fiber.StatusBadRequest, "name is required")
		}
		full := filepath.Join(backupDir, c.Params("tenant"), name)
		return c.Download(full, filepath.Base(full))
	})
}
