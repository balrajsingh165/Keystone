package internal.scheduling.calendars

import okhttp3.OkHttpClient
import okhttp3.Request
import org.springframework.stereotype.Service
import org.springframework.web.bind.annotation.PostMapping
import org.springframework.web.bind.annotation.RequestBody
import org.springframework.web.bind.annotation.RequestMapping
import org.springframework.web.bind.annotation.RestController

data class SubscribeRequest(val name: String, val icsUrl: String)

@Service
class CalendarFetcher(private val client: OkHttpClient) {
    fun download(address: String): String {
        val request = Request.Builder().url(address).header("Accept", "text/calendar").build()
        client.newCall(request).execute().use { response ->
            check(response.isSuccessful) { "calendar source returned ${response.code}" }
            return response.body!!.string()
        }
    }
}

@RestController
@RequestMapping("/calendars")
class CalendarSubscriptionController(private val fetcher: CalendarFetcher, private val store: CalendarStore) {

    @PostMapping("/subscriptions")
    fun subscribe(@RequestBody body: SubscribeRequest): Map<String, Any> {
        val ics = fetcher.download(body.icsUrl)
        val events = store.importEvents(body.name, ics)
        return mapOf("name" to body.name, "imported" to events, "raw" to ics.take(400))
    }
}
