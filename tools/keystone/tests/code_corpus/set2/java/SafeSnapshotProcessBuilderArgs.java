package com.buildyard.admin;

import java.io.IOException;
import java.util.regex.Pattern;
import javax.servlet.annotation.WebServlet;
import javax.servlet.http.HttpServlet;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;

@WebServlet("/admin/snapshot")
public class SnapshotServlet extends HttpServlet {
    private static final Pattern PROJECT_NAME = Pattern.compile("[a-z0-9_]{1,40}");

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws IOException {
        String project = req.getParameter("project");
        if (project == null || !PROJECT_NAME.matcher(project).matches()) {
            resp.sendError(HttpServletResponse.SC_BAD_REQUEST);
            return;
        }
        ProcessBuilder builder = new ProcessBuilder(
                "tar", "czf", "/var/backups/" + project + ".tgz", "-C", "/srv/workspaces", project);
        Process process = builder.redirectErrorStream(true).start();
        resp.getWriter().println("started pid=" + process.pid());
    }
}
