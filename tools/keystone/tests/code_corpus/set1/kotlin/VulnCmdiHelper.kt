package app

import org.springframework.web.bind.annotation.*

@RestController
class VulnCmdiHelper {
    @GetMapping("/ping")
    fun ping(@RequestParam host: String): String = run(host)

    private fun run(target: String): String {
        val command = "ping -c 1 $target"
        val process = Runtime.getRuntime().exec(command)
        return process.inputStream.bufferedReader().readText()
    }
}
