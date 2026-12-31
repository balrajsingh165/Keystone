package app;

import java.io.*;
import javax.servlet.http.*;
import org.apache.commons.io.FilenameUtils;

public class SafeFilenameGetName extends HttpServlet {
    private static final String UPLOAD_DIR = "/srv/uploads";

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws IOException {
        String name = FilenameUtils.getName(request.getParameter("file"));
        File target = new File(UPLOAD_DIR + File.separator + name);
        try (InputStream in = new FileInputStream(target)) {
            in.transferTo(response.getOutputStream());
        }
    }
}
