package meters

import (
	"net/http"
	"strconv"

	"github.com/gin-gonic/gin"
	"github.com/jmoiron/sqlx"
)

type Usage struct {
	Day string  `db:"day" json:"day"`
	KWh float64 `db:"kwh" json:"kwh"`
}

func UsageHandler(db *sqlx.DB) gin.HandlerFunc {
	return func(c *gin.Context) {
		days, err := strconv.Atoi(c.DefaultQuery("days", "30"))
		if err != nil || days < 1 || days > 366 {
			c.JSON(http.StatusBadRequest, gin.H{"error": "days must be between 1 and 366"})
			return
		}
		var usage []Usage
		query := "SELECT day::text AS day, kwh FROM meter_usage WHERE meter_no = $1 ORDER BY day DESC LIMIT " + strconv.Itoa(days)
		if err := db.SelectContext(c.Request.Context(), &usage, query, c.Param("meterNo")); err != nil {
			c.JSON(http.StatusInternalServerError, gin.H{"error": "lookup failed"})
			return
		}
		c.JSON(http.StatusOK, usage)
	}
}
