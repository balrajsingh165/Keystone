package app;

import java.io.IOException;
import java.sql.*;
import javax.servlet.http.*;

public class VulnSqliDirect extends HttpServlet {
    private Connection connection;

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws IOException {
        try {
            String id = request.getParameter("id");
            String sql = "SELECT * FROM users WHERE id = " + id;
            Statement statement = connection.createStatement();
            ResultSet rows = statement.executeQuery(sql);
            response.getWriter().println(rows.next());
        } catch (SQLException e) {
            response.sendError(500);
        }
    }
}
