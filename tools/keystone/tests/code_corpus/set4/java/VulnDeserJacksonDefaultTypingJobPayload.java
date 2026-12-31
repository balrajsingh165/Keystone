package example.jobs;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.jsontype.impl.LaissezFaireSubTypeValidator;
import java.io.IOException;
import java.io.InputStream;
import javax.ws.rs.Consumes;
import javax.ws.rs.POST;
import javax.ws.rs.Path;
import javax.ws.rs.core.MediaType;
import javax.ws.rs.core.Response;

@Path("/jobs")
public class VulnDeserJacksonDefaultTypingJobPayload {
    private static final ObjectMapper MAPPER = new ObjectMapper()
            .activateDefaultTyping(LaissezFaireSubTypeValidator.instance, ObjectMapper.DefaultTyping.EVERYTHING);

    @POST
    @Path("/enqueue")
    @Consumes(MediaType.APPLICATION_JSON)
    public Response enqueue(InputStream body) throws IOException {
        Object payload = MAPPER.readValue(body, Object.class);
        JobQueue.shared().submit(payload);
        return Response.accepted().entity("{\"queued\":true}").build();
    }
}
