package handlers

import (
	"fmt"
	"net/http"

	"github.com/gin-gonic/gin"
	"gorm.io/gorm"
)

type memberQuery struct {
	Team string `form:"team"`
	Role string `form:"role"`
}

func SearchMembers(db *gorm.DB) gin.HandlerFunc {
	return func(c *gin.Context) {
		var q memberQuery
		if err := c.ShouldBindQuery(&q); err != nil {
			c.JSON(http.StatusBadRequest, gin.H{"error": "bad query"})
			return
		}
		var members []map[string]interface{}
		stmt := fmt.Sprintf("SELECT id, name FROM members WHERE team = '%s' AND role = '%s'", q.Team, q.Role)
		db.Raw(stmt).Scan(&members)
		c.JSON(http.StatusOK, members)
	}
}
