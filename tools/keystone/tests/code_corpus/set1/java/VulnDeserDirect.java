package app;

import java.io.IOException;
import java.io.ObjectInputStream;
import javax.servlet.http.*;

public class VulnDeserDirect extends HttpServlet {
    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws IOException {
        try (ObjectInputStream in = new ObjectInputStream(request.getInputStream())) {
            Object order = in.readObject();
            response.getWriter().println(order);
        } catch (ClassNotFoundException e) {
            response.sendError(400);
        }
    }
}
