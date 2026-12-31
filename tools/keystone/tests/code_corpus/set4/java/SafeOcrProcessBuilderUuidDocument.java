package example.ocr;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.UUID;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/documents")
public class SafeOcrProcessBuilderUuidDocument {
    private static final Path INBOX = Paths.get("/var/lib/docflow/inbox");

    @PostMapping("/{documentId}/ocr")
    public ResponseEntity<String> ocr(@PathVariable String documentId, @RequestParam(defaultValue = "eng") String lang)
            throws IOException, InterruptedException {
        UUID id;
        try {
            id = UUID.fromString(documentId);
        } catch (IllegalArgumentException e) {
            return ResponseEntity.badRequest().body("bad document id");
        }
        if (!lang.matches("[a-z]{3}")) {
            return ResponseEntity.badRequest().body("bad language code");
        }
        Process p = new ProcessBuilder("tesseract", INBOX.resolve(id + ".png").toString(), "stdout", "-l", lang)
                .redirectErrorStream(true)
                .start();
        String text = new String(p.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
        p.waitFor();
        return ResponseEntity.ok(text);
    }
}
