package coupons

import (
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"
	"gorm.io/gorm"
)

type Voucher struct {
	ID       uint   `json:"id"`
	Code     string `json:"code"`
	Campaign string `json:"campaign"`
	Redeemed bool   `json:"redeemed"`
}

type VoucherHandler struct{ DB *gorm.DB }

func (h *VoucherHandler) Lookup(c *gin.Context) {
	prefix := strings.ToUpper(c.DefaultQuery("prefix", ""))
	campaign := c.Query("campaign")

	var found []Voucher
	q := h.DB.Model(&Voucher{}).Where("code LIKE ?", prefix+"%")
	if campaign != "" {
		q = q.Where("campaign = ? AND redeemed = ?", campaign, false)
	}
	if err := q.Order("code").Limit(100).Find(&found).Error; err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "lookup failed"})
		return
	}
	c.JSON(http.StatusOK, found)
}
