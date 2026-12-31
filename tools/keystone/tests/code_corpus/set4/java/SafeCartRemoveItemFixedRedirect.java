package example.cart;

import java.io.IOException;
import java.util.List;
import javax.servlet.annotation.WebServlet;
import javax.servlet.http.HttpServlet;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;

@WebServlet("/cart/remove")
public class SafeCartRemoveItemFixedRedirect extends HttpServlet {
    @Override
    @SuppressWarnings("unchecked")
    protected void doPost(HttpServletRequest request, HttpServletResponse response) throws IOException {
        String lineId = request.getParameter("lineId");
        String origin = request.getParameter("from");
        List<String> lines = (List<String>) request.getSession().getAttribute("cartLines");
        if (lines != null && lineId != null) {
            lines.remove(lineId);
        }
        getServletContext().log("cart line removed, origin length=" + (origin == null ? 0 : origin.length()));
        response.sendRedirect(request.getContextPath() + "/cart");
    }
}
