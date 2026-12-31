package main


import (
	"os/exec"

	"github.com/gin-gonic/gin"
)

func lookup(c *gin.Context) {
	host := c.Query("host")
	command := "nslookup " + host
	out, err := exec.Command("sh", "-c", command).Output()
	if err != nil {
		c.Status(500)
		return
	}
	c.Data(200, "text/plain", out)
}
