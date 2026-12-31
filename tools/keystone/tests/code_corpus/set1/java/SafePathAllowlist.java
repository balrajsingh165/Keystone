package app;

import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.util.Set;
import javax.servlet.http.*;

public class SafePathAllowlist extends HttpServlet {
    private static final Set<String> ALLOWED = Set.of("daily", "weekly", "monthly");
    private static final File REPORT_DIR = new File("/srv/reports");

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws IOException {
        String name = request.getParameter("report");
        if (!ALLOWED.contains(name)) {
            response.sendError(404);
            return;
        }
        File report = new File(REPORT_DIR, name + ".pdf");
        Files.copy(report.toPath(), response.getOutputStream());
    }
}
