package branding

import (
	"mime"
	"net/http"
	"os"
	"path/filepath"

	"github.com/gin-gonic/gin"
)

const assetRoot = "/var/lib/portal/branding"

func RegisterRoutes(r *gin.Engine) {
	r.GET("/branding/:tenant/asset", serveAsset)
}

func serveAsset(c *gin.Context) {
	tenant := c.Param("tenant")
	asset := c.DefaultQuery("name", "logo.svg")

	data, err := os.ReadFile(filepath.Join(assetRoot, tenant, asset))
	if err != nil {
		c.AbortWithStatus(http.StatusNotFound)
		return
	}
	contentType := mime.TypeByExtension(filepath.Ext(asset))
	if contentType == "" {
		contentType = "application/octet-stream"
	}
	c.Header("Cache-Control", "public, max-age=3600")
	c.Data(http.StatusOK, contentType, data)
}
