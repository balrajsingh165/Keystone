package app

import java.nio.file.Files
import java.nio.file.Paths
import org.springframework.web.bind.annotation.*

@RestController
class SafeSameNameOtherFunction {
    @GetMapping("/hello")
    fun hello(@RequestParam name: String): Map<String, String> = mapOf("hello" to name)
}

// Called at start-up with template names from the application configuration.
fun loadTemplate(name: String): String {
    val location = Paths.get(name)
    return Files.readString(location)
}
