package com.helpdesk.api;

import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import javax.ws.rs.GET;
import javax.ws.rs.Path;
import javax.ws.rs.QueryParam;
import javax.ws.rs.core.Response;

@Path("/tickets/attachments")
public class AttachmentResource {
    private static final File STORE = new File("/var/data/helpdesk/attachments");

    @GET
    public Response fetch(@QueryParam("ticket") String ticket, @QueryParam("name") String name)
            throws IOException {
        File folder = new File(STORE, ticket);
        File attachment = new File(folder, name);
        if (!attachment.isFile()) {
            return Response.status(Response.Status.NOT_FOUND).build();
        }
        byte[] content = Files.readAllBytes(attachment.toPath());
        return Response.ok(content).header("Content-Disposition", "attachment").build();
    }
}
