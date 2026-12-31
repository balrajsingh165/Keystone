package kudos

import (
	"fmt"
	"html"
	"net/http"

	"github.com/labstack/echo/v4"
)

func CardPreview(c echo.Context) error {
	from := html.EscapeString(c.QueryParam("from"))
	note := html.EscapeString(c.QueryParam("note"))
	page := fmt.Sprintf(`<!doctype html>
<html><body>
  <article class="kudos">
    <p>%s</p>
    <footer>from %s</footer>
  </article>
</body></html>`, note, from)
	return c.HTML(http.StatusOK, page)
}
