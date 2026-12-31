package app;

import java.io.File;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;

@org.springframework.stereotype.Controller
public class SafeSameNameOtherMethod {

    @GetMapping("/hello")
    public String hello(@RequestParam String name, Model model) {
        model.addAttribute("name", name);
        return "hello";
    }

    // Called by the scheduler with paths from the application configuration.
    void archive(String name) {
        File source = new File(name);
        source.renameTo(new File("/srv/archive/done.log"));
    }
}
