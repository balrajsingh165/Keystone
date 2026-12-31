package internal.shipping.labels

import org.springframework.http.ResponseEntity
import org.springframework.web.bind.annotation.PostMapping
import org.springframework.web.bind.annotation.RequestBody
import org.springframework.web.bind.annotation.RequestMapping
import org.springframework.web.bind.annotation.RestController
import java.util.concurrent.TimeUnit

enum class PrinterQueue(val device: String) { DOCK_A("zebra-dock-a"), DOCK_B("zebra-dock-b"), RETURNS("zebra-returns") }

data class ReprintJob(val labelId: Long, val queue: String, val copies: Int = 1)

@RestController
@RequestMapping("/labels")
class LabelReprintController(private val labels: LabelFiles) {

    @PostMapping("/reprint")
    fun reprint(@RequestBody job: ReprintJob): ResponseEntity<Map<String, Any>> {
        val queue = PrinterQueue.values().firstOrNull { it.name == job.queue.uppercase() }
            ?: return ResponseEntity.badRequest().body(mapOf("error" to "unknown printer queue"))
        val copies = job.copies.coerceIn(1, 10).toString()
        val process = ProcessBuilder("lp", "-d", queue.device, "-n", copies, labels.pathFor(job.labelId).toString())
            .redirectErrorStream(true)
            .start()
        val ok = process.waitFor(20, TimeUnit.SECONDS) && process.exitValue() == 0
        return ResponseEntity.status(if (ok) 202 else 500).body(mapOf("labelId" to job.labelId, "queued" to ok))
    }
}
