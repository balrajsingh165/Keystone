package com.profiles.web

import java.net.URI
import org.springframework.http.ResponseEntity
import org.springframework.web.bind.annotation.PostMapping
import org.springframework.web.bind.annotation.RequestBody
import org.springframework.web.bind.annotation.RestController
import org.springframework.web.client.RestTemplate

data class AvatarImport(val userId: Long, val sourceUrl: String)

@RestController
class AvatarController(private val rest: RestTemplate, private val store: AvatarStore) {

    private fun download(source: String): ByteArray? =
        rest.getForObject(URI(source), ByteArray::class.java)

    @PostMapping("/profile/avatar/import")
    fun importAvatar(@RequestBody request: AvatarImport): ResponseEntity<Map<String, Any>> {
        val bytes = download(request.sourceUrl)
            ?: return ResponseEntity.badRequest().build()
        store.save(request.userId, bytes)
        return ResponseEntity.ok(mapOf("userId" to request.userId, "size" to bytes.size))
    }
}
