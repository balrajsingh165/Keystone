package handlers

import (
	"database/sql"
	"fmt"
	"net/http"

	"github.com/gin-gonic/gin"
)

func ListMembers(db *sql.DB) gin.HandlerFunc {
	return func(c *gin.Context) {
		column := "name"
		switch c.Query("sort") {
		case "joined":
			column = "joined_at"
		case "role":
			column = "role"
		}
		query := fmt.Sprintf("SELECT id, name FROM members WHERE team = $1 ORDER BY %s", column)
		rows, err := db.QueryContext(c.Request.Context(), query, c.Query("team"))
		if err != nil {
			c.JSON(http.StatusInternalServerError, gin.H{"error": "query failed"})
			return
		}
		defer rows.Close()
		c.JSON(http.StatusOK, scanMembers(rows))
	}
}
