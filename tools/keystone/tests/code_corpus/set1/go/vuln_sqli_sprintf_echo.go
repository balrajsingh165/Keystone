package main


import (
	"database/sql"
	"fmt"

	"github.com/labstack/echo/v4"
)

var db *sql.DB

func findUsers(c echo.Context) error {
	name := c.QueryParam("name")
	query := fmt.Sprintf("SELECT * FROM users WHERE name = '%s'", name)
	rows, err := db.Query(query)
	if err != nil {
		return err
	}
	defer rows.Close()
	return c.NoContent(204)
}
