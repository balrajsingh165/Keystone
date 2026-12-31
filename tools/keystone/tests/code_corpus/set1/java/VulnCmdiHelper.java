package app;

import java.io.IOException;
import org.springframework.web.bind.annotation.*;

@RestController
public class VulnCmdiHelper {

    @GetMapping("/ping")
    public String ping(@RequestParam String host) throws IOException {
        return run(host);
    }

    private String run(String target) throws IOException {
        String command = "ping -c 1 " + target;
        Process process = Runtime.getRuntime().exec(command);
        return new String(process.getInputStream().readAllBytes());
    }
}
