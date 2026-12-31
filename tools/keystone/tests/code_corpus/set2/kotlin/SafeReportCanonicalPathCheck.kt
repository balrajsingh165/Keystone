package com.reporting.web

import java.io.File
import org.springframework.http.MediaType
import org.springframework.http.ResponseEntity
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.RequestParam
import org.springframework.web.bind.annotation.RestController

@RestController
class ReportFileController {
    private val root = File("/var/data/reports").canonicalFile

    @GetMapping("/reports/file")
    fun file(@RequestParam name: String): ResponseEntity<ByteArray> {
        val requested = File(root, name).canonicalFile
        if (!requested.toPath().startsWith(root.toPath()) || !requested.isFile) {
            return ResponseEntity.notFound().build()
        }
        return ResponseEntity.ok()
            .contentType(MediaType.APPLICATION_OCTET_STREAM)
            .body(requested.readBytes())
    }
}
