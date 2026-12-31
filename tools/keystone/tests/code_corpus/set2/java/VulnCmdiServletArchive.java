package com.buildyard.admin;

import java.io.IOException;
import javax.servlet.annotation.WebServlet;
import javax.servlet.http.HttpServlet;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;

@WebServlet("/admin/archive")
public class ArchiveServlet extends HttpServlet {
    private static final String WORKSPACES = "/srv/workspaces";

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws IOException {
        String project = req.getParameter("project");
        String[] command = {
            "/bin/sh", "-c",
            "tar czf /var/backups/" + project + ".tgz -C " + WORKSPACES + " " + project
        };
        Process process = new ProcessBuilder(command).redirectErrorStream(true).start();
        try {
            resp.getWriter().println("exit=" + process.waitFor());
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            resp.sendError(HttpServletResponse.SC_INTERNAL_SERVER_ERROR);
        }
    }
}
