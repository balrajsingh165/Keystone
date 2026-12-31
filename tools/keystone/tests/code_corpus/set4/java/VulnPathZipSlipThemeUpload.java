package example.themes;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardCopyOption;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

@RestController
public class VulnPathZipSlipThemeUpload {
    private static final Path THEMES = Paths.get("/opt/storefront/themes");

    @PostMapping("/admin/themes/{themeId}")
    public ResponseEntity<String> install(@PathVariable long themeId,
                                          @RequestParam("bundle") MultipartFile bundle) throws IOException {
        Path themeDir = THEMES.resolve(Long.toString(themeId));
        int count = 0;
        try (ZipInputStream zip = new ZipInputStream(bundle.getInputStream())) {
            for (ZipEntry entry = zip.getNextEntry(); entry != null; entry = zip.getNextEntry()) {
                if (entry.isDirectory()) continue;
                Path out = themeDir.resolve(entry.getName());
                Files.createDirectories(out.getParent());
                Files.copy(zip, out, StandardCopyOption.REPLACE_EXISTING);
                count++;
            }
        }
        return ResponseEntity.ok("installed " + count + " files");
    }
}
