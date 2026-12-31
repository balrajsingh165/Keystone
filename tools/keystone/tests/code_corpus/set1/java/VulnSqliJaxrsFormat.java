package app;

import java.util.List;
import javax.persistence.EntityManager;
import javax.ws.rs.*;
import javax.ws.rs.core.Response;

@Path("/users")
public class VulnSqliJaxrsFormat {
    private EntityManager em;

    @GET
    public Response find(@QueryParam("name") String name) {
        String sql = String.format("SELECT * FROM users WHERE name = '%s'", name);
        List<?> rows = em.createNativeQuery(sql).getResultList();
        return Response.ok(rows).build();
    }
}
