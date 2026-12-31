package coupons

import (
	"net/http"

	"github.com/gin-gonic/gin"
	"gorm.io/gorm"
)

type Coupon struct {
	ID       uint   `json:"id"`
	Code     string `json:"code"`
	Campaign string `json:"campaign"`
	Redeemed bool   `json:"redeemed"`
}

type Handler struct{ DB *gorm.DB }

func (h *Handler) Search(c *gin.Context) {
	prefix := c.DefaultQuery("prefix", "")
	campaign := c.Query("campaign")

	var found []Coupon
	q := h.DB.Model(&Coupon{}).Where("code LIKE '" + prefix + "%'")
	if campaign != "" {
		q = q.Where("campaign = ?", campaign)
	}
	if err := q.Order("code").Limit(100).Find(&found).Error; err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "lookup failed"})
		return
	}
	c.JSON(http.StatusOK, found)
}
