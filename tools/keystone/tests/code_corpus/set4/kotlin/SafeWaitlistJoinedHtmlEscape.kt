package example.waitlist

import org.springframework.http.MediaType
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.RequestParam
import org.springframework.web.bind.annotation.RestController
import org.springframework.web.util.HtmlUtils

@RestController
class WaitlistPageController {

    @GetMapping("/waitlist/joined", produces = [MediaType.TEXT_HTML_VALUE])
    fun joined(@RequestParam name: String, @RequestParam(defaultValue = "1") position: Int): String {
        val displayName = HtmlUtils.htmlEscape(name)
        return """
            <html><body>
              <h1>You're on the list, $displayName</h1>
              <p>Current position: $position</p>
            </body></html>
        """.trimIndent()
    }
}
