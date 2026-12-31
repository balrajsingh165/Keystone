package internal.gateway.catalog;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import javax.ws.rs.*;
import javax.ws.rs.core.MediaType;
import javax.ws.rs.core.Response;

@Path("/catalog/specs")
class SpecImportResource {
    private final HttpClient http = HttpClient.newBuilder()
            .followRedirects(HttpClient.Redirect.NORMAL)
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @POST
    @Path("/import")
    @Produces(MediaType.APPLICATION_JSON)
    public Response importSpec(@FormParam("specUrl") String specUrl, @FormParam("service") String service)
            throws Exception {
        HttpRequest fetch = HttpRequest.newBuilder(URI.create(specUrl))
                .timeout(Duration.ofSeconds(15))
                .header("Accept", "application/json, application/yaml")
                .GET()
                .build();
        HttpResponse<String> upstream = http.send(fetch, HttpResponse.BodyHandlers.ofString());
        SpecStore.save(service, upstream.body());
        return Response.status(upstream.statusCode()).entity(upstream.body()).build();
    }
}
