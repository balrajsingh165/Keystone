package app

import org.springframework.web.bind.annotation.*

private val ALLOWED_TOOLS = setOf("status", "version", "uptime")

@RestController
class SafeAllowlistCommand {
    @GetMapping("/tool")
    fun tool(@RequestParam name: String): String {
        val tool = if (name in ALLOWED_TOOLS) name else "status"
        val process = ProcessBuilder("svc-tool", tool).start()
        return process.inputStream.bufferedReader().readText()
    }
}
