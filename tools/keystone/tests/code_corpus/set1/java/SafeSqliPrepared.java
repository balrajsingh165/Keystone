package app;

import java.sql.*;
import javax.servlet.http.*;

public class SafeSqliPrepared extends HttpServlet {
    private Connection connection;

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws java.io.IOException {
        try {
            String id = request.getParameter("id");
            String sql = "SELECT * FROM users WHERE id = ?";
            PreparedStatement statement = connection.prepareStatement(sql);
            statement.setString(1, id);
            ResultSet rows = statement.executeQuery();
            response.getWriter().println(rows.next());
        } catch (SQLException e) {
            response.sendError(500);
        }
    }
}
