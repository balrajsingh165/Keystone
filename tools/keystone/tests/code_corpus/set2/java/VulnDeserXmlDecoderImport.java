package com.dashboards.web;

import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.beans.XMLDecoder;
import java.io.IOException;

@WebServlet("/layouts/import")
public class LayoutImportServlet extends HttpServlet {

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws IOException {
        Object layout;
        try (XMLDecoder decoder = new XMLDecoder(req.getInputStream())) {
            layout = decoder.readObject();
        }
        req.getSession().setAttribute("dashboardLayout", layout);
        resp.setStatus(HttpServletResponse.SC_NO_CONTENT);
    }
}
