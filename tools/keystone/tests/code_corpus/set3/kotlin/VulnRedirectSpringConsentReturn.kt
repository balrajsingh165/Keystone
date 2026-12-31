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
class ConsentController(private val consentLog: ConsentLog) {

    @GetMapping("/consent/accept")
    fun accept(
        @RequestParam(name = "level", defaultValue = "essential") level: String,
        @RequestParam(name = "returnTo", required = false) returnTo: String?,
        response: HttpServletResponse
    ): ResponseEntity<Void> {
        val granted = if (level == "all") "all" else "essential"
        consentLog.record(granted)
        response.addCookie(Cookie("consent_level", granted).apply { maxAge = 31_536_000 })
        val destination = returnTo?.takeIf { it.isNotBlank() } ?: "/"
        return ResponseEntity.status(HttpStatus.FOUND).location(URI.create(destination)).build()
    }
}
