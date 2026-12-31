package internal.claims.wizard;

import java.io.IOException;
import java.io.InputStream;
import java.io.ObjectInputStream;
import java.util.List;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
class WizardDefaultsController {
    private static final String DEFAULTS_RESOURCE = "/defaults/claim-wizard-steps.ser";

    @SuppressWarnings("unchecked")
    private List<WizardStep> loadBundledSteps() throws IOException, ClassNotFoundException {
        try (InputStream bundled = WizardDefaultsController.class.getResourceAsStream(DEFAULTS_RESOURCE);
             ObjectInputStream in = new ObjectInputStream(bundled)) {
            return (List<WizardStep>) in.readObject();
        }
    }

    @GetMapping("/claims/wizard/defaults")
    public ResponseEntity<WizardStep> defaultsFor(@RequestParam(defaultValue = "0") int step) throws Exception {
        List<WizardStep> steps = loadBundledSteps();
        if (step < 0 || step >= steps.size()) {
            return ResponseEntity.notFound().build();
        }
        return ResponseEntity.ok(steps.get(step));
    }
}
