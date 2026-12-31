package pairing

import (
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"
)

const confirmPage = `<!doctype html>
<html><body>
  <h1>Pair device {{DEVICE}}?</h1>
  <form method="post" action="/pair/confirm">
    <input type="hidden" name="code" value="{{CODE}}">
    <button type="submit">Confirm</button>
  </form>
</body></html>`

func ShowConfirm(c *gin.Context) {
	code := strings.ToUpper(c.Query("code"))
	device := c.DefaultQuery("device", "your TV")

	page := strings.NewReplacer("{{DEVICE}}", device, "{{CODE}}", code).Replace(confirmPage)
	c.Data(http.StatusOK, "text/html; charset=utf-8", []byte(page))
}
