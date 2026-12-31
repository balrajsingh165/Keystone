package app;

import java.io.*;
import org.springframework.web.bind.annotation.*;

@RestController
public class VulnPathMultiline {
    private static final String UPLOAD_DIR = "/srv/uploads";

    @GetMapping("/files")
    public byte[] download(@RequestParam("file") String fileName) throws IOException {
        try (InputStream in = new FileInputStream(
                UPLOAD_DIR + File.separator + fileName)) {
            return in.readAllBytes();
        }
    }
}
