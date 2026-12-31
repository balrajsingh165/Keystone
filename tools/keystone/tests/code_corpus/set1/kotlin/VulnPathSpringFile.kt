package app

import java.io.File
import org.springframework.web.bind.annotation.*

@RestController
class VulnPathSpringFile {
    @GetMapping("/download")
    fun download(@RequestParam name: String): ByteArray {
        val target = File("/srv/uploads/$name")
        return target.readBytes()
    }
}
