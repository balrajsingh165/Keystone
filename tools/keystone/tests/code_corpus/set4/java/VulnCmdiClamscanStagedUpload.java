package example.intake;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import org.springframework.stereotype.Service;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/intake")
public class VulnCmdiClamscanStagedUpload {
    private final ScanService scanService = new ScanService();

    @PostMapping("/scan")
    public Map<String, Object> scan(@RequestBody Map<String, String> body) throws Exception {
        String report = scanService.scanStaged(body.get("stagedName"));
        return Map.of("clean", report.contains("OK"), "report", report);
    }
}

@Service
class ScanService {
    private static final String STAGING_DIR = "/var/spool/intake/staging/";

    String scanStaged(String stagedName) throws IOException, InterruptedException {
        String[] command = {"/bin/sh", "-c", "clamscan --no-summary " + STAGING_DIR + stagedName};
        Process process = Runtime.getRuntime().exec(command);
        String output = new String(process.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
        process.waitFor();
        return output;
    }
}
