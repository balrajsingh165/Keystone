package internal.onboarding.kyc;

import java.io.File;
import java.io.IOException;
import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

@RestController
@RequestMapping("/kyc")
class IdentityDocumentController {
    private final File uploadRoot = new File("/data/kyc/incoming");

    @PostMapping("/{applicantId}/documents")
    @ResponseStatus(HttpStatus.CREATED)
    public Map<String, Object> upload(@PathVariable long applicantId,
                                      @RequestParam("document") MultipartFile document) throws IOException {
        File applicantDir = new File(uploadRoot, Long.toString(applicantId));
        applicantDir.mkdirs();
        File destination = new File(applicantDir, document.getOriginalFilename());
        document.transferTo(destination);
        return Map.of("stored", destination.getName(), "bytes", document.getSize());
    }
}
