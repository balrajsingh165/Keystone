package links

import (
	"net/http"
	"net/url"

	"github.com/gin-gonic/gin"
)

var partnerHosts = map[string]bool{
	"shop.partner-one.example":  true,
	"deals.partner-two.example": true,
}

func PartnerRedirect(c *gin.Context) {
	dest, err := url.Parse(c.Query("to"))
	if err != nil || dest.Scheme != "https" || !partnerHosts[dest.Hostname()] {
		c.Redirect(http.StatusFound, "/partners")
		return
	}
	c.Redirect(http.StatusFound, dest.String())
}
