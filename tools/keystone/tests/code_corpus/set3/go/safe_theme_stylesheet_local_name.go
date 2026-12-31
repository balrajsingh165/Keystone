package branding

import (
	"net/http"
	"os"
	"path/filepath"
	"strconv"

	"github.com/gin-gonic/gin"
)

const themeRoot = "/var/lib/portal/themes"

func RegisterThemeRoutes(r *gin.Engine) {
	r.GET("/themes/:tenant/stylesheet", serveStylesheet)
}

func serveStylesheet(c *gin.Context) {
	tenantID, err := strconv.ParseUint(c.Param("tenant"), 10, 32)
	if err != nil {
		c.AbortWithStatus(http.StatusBadRequest)
		return
	}
	name := c.DefaultQuery("name", "theme.css")
	if !filepath.IsLocal(name) || filepath.Ext(name) != ".css" {
		c.AbortWithStatus(http.StatusBadRequest)
		return
	}
	data, err := os.ReadFile(filepath.Join(themeRoot, strconv.FormatUint(tenantID, 10), name))
	if err != nil {
		c.AbortWithStatus(http.StatusNotFound)
		return
	}
	c.Data(http.StatusOK, "text/css; charset=utf-8", data)
}
