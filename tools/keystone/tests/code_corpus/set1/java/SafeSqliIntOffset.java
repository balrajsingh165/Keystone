package app;

import java.sql.*;
import javax.servlet.http.*;

public class SafeSqliIntOffset extends HttpServlet {
    private Connection connection;

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws java.io.IOException {
        try {
            int page = Integer.parseInt(request.getParameter("page"));
            int offset = page * 20;
            String sql = "SELECT * FROM items ORDER BY id LIMIT 20 OFFSET " + offset;
            ResultSet rows = connection.createStatement().executeQuery(sql);
            response.getWriter().println(rows.next());
        } catch (SQLException | NumberFormatException e) {
            response.sendError(400);
        }
    }
}
