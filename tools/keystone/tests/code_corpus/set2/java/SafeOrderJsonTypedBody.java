package com.checkout.intake;

import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.util.Map;

public class OrderIntakeServlet extends HttpServlet {
    private static final ObjectMapper MAPPER = new ObjectMapper();

    public static class OrderRequest {
        public String sku;
        public int quantity;
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws IOException {
        OrderRequest order = MAPPER.readValue(req.getInputStream(), OrderRequest.class);
        if (order.sku == null || order.quantity < 1) {
            resp.sendError(HttpServletResponse.SC_BAD_REQUEST);
            return;
        }
        resp.setContentType("application/json");
        MAPPER.writeValue(resp.getWriter(), Map.of("accepted", order.sku, "quantity", order.quantity));
    }
}
