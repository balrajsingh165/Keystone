package example.fonts;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

@RestController
public class SafeFontPackUnzipNormalizedEntry {
    private static final Path FONTS = Path.of("/opt/storefront/fonts").toAbsolutePath().normalize();

    @PostMapping("/admin/fonts")
    public ResponseEntity<String> upload(@RequestParam("pack") MultipartFile pack) throws IOException {
        int count = 0;
        try (ZipInputStream zip = new ZipInputStream(pack.getInputStream())) {
            ZipEntry entry;
            while ((entry = zip.getNextEntry()) != null) {
                Path out = FONTS.resolve(entry.getName()).normalize();
                if (!out.startsWith(FONTS)) {
                    return ResponseEntity.badRequest().body("archive contains an illegal entry");
                }
                if (entry.isDirectory()) continue;
                Files.createDirectories(out.getParent());
                Files.copy(zip, out, StandardCopyOption.REPLACE_EXISTING);
                count++;
            }
        }
        return ResponseEntity.ok("stored " + count + " files");
    }
}
