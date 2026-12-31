package handlers

import (
	"html"
	"net/http"
	"strings"

	"github.com/labstack/echo/v4"
)

func SearchPage(c echo.Context) error {
	query := c.QueryParam("q")
	results := lookupArticles(query)

	var page strings.Builder
	page.WriteString("<html><body><h1>Search: " + query + "</h1><ul>")
	for _, article := range results {
		page.WriteString("<li>" + html.EscapeString(article.Title) + "</li>")
	}
	page.WriteString("</ul></body></html>")
	return c.HTML(http.StatusOK, page.String())
}
