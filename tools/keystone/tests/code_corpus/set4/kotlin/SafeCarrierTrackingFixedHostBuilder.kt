package example.tracking

import okhttp3.HttpUrl
import okhttp3.OkHttpClient
import okhttp3.Request
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.PathVariable
import org.springframework.web.bind.annotation.RequestParam
import org.springframework.web.bind.annotation.RestController

enum class Carrier { NORTHLINE, BLUEFREIGHT, PARCELHOP }

@RestController
class CarrierTrackingController {
    private val client = OkHttpClient()

    @GetMapping("/tracking/{carrier}")
    fun track(@PathVariable carrier: Carrier, @RequestParam("no") trackingNo: String): String {
        val url = HttpUrl.Builder()
            .scheme("https")
            .host("carriers.gateway.internal")
            .addPathSegment("v1")
            .addPathSegment(carrier.name.lowercase())
            .addPathSegment("shipments")
            .addQueryParameter("tracking", trackingNo)
            .build()
        client.newCall(Request.Builder().url(url).build()).execute().use { response ->
            return response.body?.string().orEmpty()
        }
    }
}
