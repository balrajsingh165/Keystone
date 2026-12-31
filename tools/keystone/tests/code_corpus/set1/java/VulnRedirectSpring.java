package app;

import java.io.IOException;
import javax.servlet.http.HttpServletResponse;
import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.*;

@Controller
public class VulnRedirectSpring {
    @GetMapping("/login/done")
    public void done(@RequestParam String next, HttpServletResponse response)
            throws IOException {
        response.sendRedirect(next);
    }
}
