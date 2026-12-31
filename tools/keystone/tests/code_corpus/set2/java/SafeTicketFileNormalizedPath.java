package com.helpdesk.api;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Paths;
import javax.ws.rs.GET;
import javax.ws.rs.Path;
import javax.ws.rs.QueryParam;
import javax.ws.rs.core.Response;

@Path("/tickets/files")
public class TicketFileResource {
    private static final java.nio.file.Path STORE =
            Paths.get("/var/data/helpdesk/files").toAbsolutePath().normalize();

    @GET
    public Response fetch(@QueryParam("name") String name) throws IOException {
        if (name == null || name.isEmpty()) {
            return Response.status(Response.Status.BAD_REQUEST).build();
        }
        java.nio.file.Path target = STORE.resolve(name).normalize();
        if (!target.startsWith(STORE) || !Files.isRegularFile(target)) {
            return Response.status(Response.Status.NOT_FOUND).build();
        }
        return Response.ok(Files.readAllBytes(target)).build();
    }
}
