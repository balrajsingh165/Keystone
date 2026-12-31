package internal.support.kb

import io.ktor.http.*
import io.ktor.server.application.*
import io.ktor.server.response.*
import io.ktor.server.routing.*

fun Route.knowledgeBaseRoutes(articles: ArticleRepository) {
    get("/kb/{topic}") {
        val topic = call.parameters["topic"].orEmpty()
        val article = articles.findBySlug(topic)
        if (article != null) {
            call.respondText(article.renderedHtml, ContentType.Text.Html)
            return@get
        }
        val searched = call.request.queryParameters["q"] ?: topic
        call.respondText(
            """
            <html><body>
              <h1>No article found for "$searched"</h1>
              <p>Try <a href="/kb/search">searching the knowledge base</a>.</p>
            </body></html>
            """.trimIndent(),
            ContentType.Text.Html,
            HttpStatusCode.NotFound
        )
    }
}
