package internal.inventory.api

import io.ktor.server.application.*
import io.ktor.server.response.*
import io.ktor.server.routing.*
import org.jetbrains.exposed.sql.and
import org.jetbrains.exposed.sql.select
import org.jetbrains.exposed.sql.transactions.transaction

fun findReservations(warehouseCode: String, customerRef: String?): List<Map<String, Any>> = transaction {
    Reservations
        .select {
            val byWarehouse = Reservations.warehouseCode eq warehouseCode
            if (customerRef != null) byWarehouse and (Reservations.customerRef eq customerRef) else byWarehouse
        }
        .limit(200)
        .map { mapOf("sku" to it[Reservations.sku], "qty" to it[Reservations.quantity]) }
}

fun Route.reservationRoutes() {
    get("/inventory/reservations") {
        val warehouse = call.request.queryParameters["warehouse"] ?: "MAIN"
        call.respond(findReservations(warehouse, call.request.queryParameters["customer"]))
    }
}
