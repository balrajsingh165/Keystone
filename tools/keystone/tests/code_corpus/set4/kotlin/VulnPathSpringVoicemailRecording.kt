package example.telephony

import org.springframework.core.io.InputStreamResource
import org.springframework.http.MediaType
import org.springframework.http.ResponseEntity
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.PathVariable
import org.springframework.web.bind.annotation.RequestParam
import org.springframework.web.bind.annotation.RestController
import java.nio.file.Files
import java.nio.file.Paths

@RestController
class VoicemailController {
    private val recordingsRoot = Paths.get("/var/spool/voicemail")

    @GetMapping("/mailboxes/{mailbox}/recordings")
    fun recording(@PathVariable mailbox: Int, @RequestParam("clip") clip: String): ResponseEntity<InputStreamResource> {
        val file = recordingsRoot.resolve(mailbox.toString()).resolve(clip)
        if (!Files.exists(file)) {
            return ResponseEntity.notFound().build()
        }
        return ResponseEntity.ok()
            .contentType(MediaType.parseMediaType("audio/ogg"))
            .body(InputStreamResource(Files.newInputStream(file)))
    }
}
