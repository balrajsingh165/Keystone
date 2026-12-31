package example.cart;

import java.io.IOException;
import javax.servlet.annotation.WebServlet;
import javax.servlet.http.HttpServlet;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;
import javax.servlet.http.HttpSession;

@WebServlet("/cart/add")
public class VulnRedirectServletContinueShopping extends HttpServlet {
    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response) throws IOException {
        HttpSession session = request.getSession(true);
        String sku = request.getParameter("sku");
        if (sku != null && sku.matches("[A-Z0-9-]{4,20}")) {
            session.setAttribute("lastAddedSku", sku);
        }
        String continueTo = request.getParameter("continue");
        if (continueTo == null || continueTo.isEmpty()) {
            continueTo = request.getContextPath() + "/cart";
        }
        response.sendRedirect(continueTo);
    }
}
