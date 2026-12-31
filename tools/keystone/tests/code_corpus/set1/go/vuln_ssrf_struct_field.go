package main


import (
	"io"
	"net/http"

	"github.com/gin-gonic/gin"
)

type webhookRequest struct {
	URL string `json:"url"`
}

func testWebhook(c *gin.Context) {
	var req webhookRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.Status(400)
		return
	}
	resp, err := http.Get(req.URL)
	if err != nil {
		c.Status(502)
		return
	}
	defer resp.Body.Close()
	io.Copy(c.Writer, resp.Body)
}
