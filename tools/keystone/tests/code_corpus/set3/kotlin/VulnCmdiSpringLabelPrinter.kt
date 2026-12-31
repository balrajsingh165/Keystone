package internal.shipping.labels

import org.springframework.http.ResponseEntity
import org.springframework.web.bind.annotation.PostMapping
import org.springframework.web.bind.annotation.RequestBody
import org.springframework.web.bind.annotation.RequestMapping
import org.springframework.web.bind.annotation.RestController
import java.util.concurrent.TimeUnit

data class PrintJob(val labelId: Long, val printerQueue: String, val copies: Int = 1)

@RestController
@RequestMapping("/labels")
class LabelPrintController(private val labels: LabelFiles) {

    @PostMapping("/print")
    fun print(@RequestBody job: PrintJob): ResponseEntity<Map<String, Any>> {
        val pdf = labels.pathFor(job.labelId)
        val command = "lp -d ${job.printerQueue} -n ${job.copies} $pdf"
        val process = Runtime.getRuntime().exec(arrayOf("/bin/sh", "-c", command))
        val finished = process.waitFor(20, TimeUnit.SECONDS)
        val ok = finished && process.exitValue() == 0
        return ResponseEntity.status(if (ok) 202 else 500)
            .body(mapOf("labelId" to job.labelId, "queued" to ok))
    }
}
