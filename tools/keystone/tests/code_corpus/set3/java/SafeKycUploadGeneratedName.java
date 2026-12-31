package internal.onboarding.kyc;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Map;
import java.util.UUID;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

@RestController
@RequestMapping("/kyc")
class ProofOfAddressController {
    private static final Map<String, String> EXTENSIONS = Map.of("application/pdf", ".pdf", "image/png", ".png", "image/jpeg", ".jpg");
    private final Path uploadRoot = Path.of("/data/kyc/incoming");
    private final DocumentIndex index;

    ProofOfAddressController(DocumentIndex index) { this.index = index; }

    @PostMapping("/{applicantId}/proof-of-address")
    public ResponseEntity<Map<String, Object>> upload(@PathVariable long applicantId,
                                                      @RequestParam("document") MultipartFile document) throws IOException {
        String extension = EXTENSIONS.get(String.valueOf(document.getContentType()));
        if (extension == null) {
            return ResponseEntity.status(415).body(Map.of("error", "unsupported document type"));
        }
        String storedName = UUID.randomUUID() + extension;
        Path destination = uploadRoot.resolve(Long.toString(applicantId)).resolve(storedName);
        Files.createDirectories(destination.getParent());
        document.transferTo(destination);
        index.record(applicantId, storedName, document.getOriginalFilename());
        return ResponseEntity.status(201).body(Map.of("stored", storedName));
    }
}
