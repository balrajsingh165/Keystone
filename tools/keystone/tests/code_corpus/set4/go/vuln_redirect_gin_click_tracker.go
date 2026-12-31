package links

import (
	"log"
	"net/http"

	"github.com/gin-gonic/gin"
)

type ClickRecorder interface {
	Record(campaign, destination, ip string) error
}

func RegisterOutbound(r *gin.Engine, clicks ClickRecorder) {
	r.GET("/out", func(c *gin.Context) {
		dest := c.DefaultQuery("to", "/")
		campaign := c.Query("c")
		if err := clicks.Record(campaign, dest, c.ClientIP()); err != nil {
			log.Printf("click not recorded: %v", err)
		}
		c.Redirect(http.StatusFound, dest)
	})
}
