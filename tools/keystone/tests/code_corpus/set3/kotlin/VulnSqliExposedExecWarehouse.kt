package internal.inventory.api

import io.ktor.server.application.*
import io.ktor.server.response.*
import io.ktor.server.routing.*
import org.jetbrains.exposed.sql.transactions.transaction

data class StockLevel(val sku: String, val warehouse: String, val onHand: Int)

fun loadStockLevels(warehouseCode: String, belowReorder: Boolean): List<StockLevel> = transaction {
    val reorderClause = if (belowReorder) " AND on_hand < reorder_point" else ""
    val levels = mutableListOf<StockLevel>()
    exec("SELECT sku, warehouse_code, on_hand FROM stock_levels WHERE warehouse_code = '$warehouseCode'$reorderClause") { rs ->
        while (rs.next()) {
            levels += StockLevel(rs.getString("sku"), rs.getString("warehouse_code"), rs.getInt("on_hand"))
        }
    }
    levels
}

fun Route.stockRoutes() {
    get("/inventory/stock") {
        val warehouse = call.request.queryParameters["warehouse"] ?: "MAIN"
        val low = call.request.queryParameters["low"] == "true"
        call.respond(loadStockLevels(warehouse, low))
    }
}
