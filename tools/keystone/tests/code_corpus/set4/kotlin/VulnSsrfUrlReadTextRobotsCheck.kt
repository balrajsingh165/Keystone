package example.seo

import org.springframework.stereotype.Service
import org.springframework.web.bind.annotation.PostMapping
import org.springframework.web.bind.annotation.RequestBody
import org.springframework.web.bind.annotation.RestController
import java.net.URL

data class RobotsCheckRequest(val site: String, val userAgent: String = "*")

@Service
class RobotsFetcher {
    fun fetch(site: String): String = URL(site.trimEnd('/') + "/robots.txt").readText()
}

@RestController
class RobotsCheckController(private val fetcher: RobotsFetcher) {

    @PostMapping("/seo/robots-check")
    fun check(@RequestBody req: RobotsCheckRequest): Map<String, Any> {
        val body = fetcher.fetch(req.site)
        val disallowed = body.lines()
            .filter { it.startsWith("Disallow:", ignoreCase = true) }
            .map { it.substringAfter(":").trim() }
        return mapOf("site" to req.site, "agent" to req.userAgent, "disallowed" to disallowed)
    }
}
