package app

import java.io.ObjectInputStream
import javax.servlet.http.HttpServletRequest
import org.springframework.web.bind.annotation.*

@RestController
class VulnDeserDirect {
    @PostMapping("/orders/import")
    fun import(request: HttpServletRequest): String {
        val order = ObjectInputStream(request.inputStream).readObject()
        return order.toString()
    }
}
