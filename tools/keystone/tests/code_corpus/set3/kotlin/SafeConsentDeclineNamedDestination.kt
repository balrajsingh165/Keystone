package internal.privacy.consent

import jakarta.servlet.http.Cookie
import jakarta.servlet.http.HttpServletResponse
import org.springframework.http.HttpStatus
import org.springframework.http.ResponseEntity
import org.springframework.stereotype.Controller
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.RequestParam
import java.net.URI

@Controller
class ConsentDeclineController(private val consentLog: ConsentLog) {

    private val destinations = mapOf(
        "home" to "/",
        "account" to "/account/privacy",
        "checkout" to "/checkout/review"
    )

    @GetMapping("/consent/decline")
    fun decline(
        @RequestParam(name = "from", defaultValue = "home") from: String,
        response: HttpServletResponse
    ): ResponseEntity<Void> {
        consentLog.record("essential")
        response.addCookie(Cookie("consent_level", "essential").apply { maxAge = 31_536_000 })
        val destination = destinations[from] ?: destinations.getValue("home")
        return ResponseEntity.status(HttpStatus.FOUND).location(URI.create(destination)).build()
    }
}
