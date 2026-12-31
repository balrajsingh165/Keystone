package webmention

import (
	"io"
	"net/http"
	"strings"
	"time"

	"github.com/gin-gonic/gin"
)

var httpClient = &http.Client{Timeout: 8 * time.Second}

func Receive(c *gin.Context) {
	source := c.PostForm("source")
	target := c.PostForm("target")
	req, err := http.NewRequestWithContext(c.Request.Context(), http.MethodGet, source, nil)
	if err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "source is not a valid URL"})
		return
	}
	resp, err := httpClient.Do(req)
	if err != nil {
		c.JSON(http.StatusBadGateway, gin.H{"error": err.Error()})
		return
	}
	defer resp.Body.Close()
	page, _ := io.ReadAll(io.LimitReader(resp.Body, 1<<20))
	c.JSON(http.StatusAccepted, gin.H{"source": source, "mentionsTarget": strings.Contains(string(page), target)})
}
