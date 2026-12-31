package app

import java.net.URL
import org.springframework.web.bind.annotation.*

@RestController
class VulnSsrfDirect {
    @GetMapping("/proxy")
    fun proxy(@RequestParam url: String): String = URL(url).readText()
}
