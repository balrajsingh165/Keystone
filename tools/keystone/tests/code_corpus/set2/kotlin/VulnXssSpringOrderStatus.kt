package com.storefront.web

import org.springframework.http.MediaType
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.RequestParam
import org.springframework.web.bind.annotation.RestController

@RestController
class OrderStatusController(private val orders: OrderRepository) {

    @GetMapping("/orders/status", produces = [MediaType.TEXT_HTML_VALUE])
    fun status(@RequestParam ref: String): String {
        val order = orders.findByReference(ref)
        val message = if (order == null) {
            "No order found for reference <b>$ref</b>"
        } else {
            "Order ${order.id} is ${order.state}"
        }
        return "<html><body><p>$message</p></body></html>"
    }
}
