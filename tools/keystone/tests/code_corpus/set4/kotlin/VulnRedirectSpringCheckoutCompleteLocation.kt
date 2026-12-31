package example.checkout

import org.springframework.http.HttpStatus
import org.springframework.http.ResponseEntity
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.RequestParam
import org.springframework.web.bind.annotation.RestController
import java.net.URI

interface OrderLedger {
    fun markPaid(orderNo: Long)
}

@RestController
class PaymentReturnController(private val orders: OrderLedger) {

    @GetMapping("/checkout/complete")
    fun complete(
        @RequestParam("order") orderNo: Long,
        @RequestParam("back", required = false) back: String?,
    ): ResponseEntity<Void> {
        orders.markPaid(orderNo)
        val target = back?.takeIf { it.isNotBlank() } ?: "/orders/$orderNo"
        return ResponseEntity.status(HttpStatus.FOUND)
            .location(URI.create(target))
            .build()
    }
}
