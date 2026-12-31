package internal.claims.wizard;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.ObjectInputStream;
import java.util.Base64;
import javax.servlet.http.HttpServletRequest;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.PostMapping;

@Controller
class ClaimWizardController {

    private ClaimDraft restoreDraft(String encoded) throws IOException, ClassNotFoundException {
        byte[] raw = Base64.getUrlDecoder().decode(encoded);
        try (ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(raw))) {
            return (ClaimDraft) in.readObject();
        }
    }

    @PostMapping("/claims/wizard/next")
    public String nextStep(HttpServletRequest request, Model model) throws Exception {
        ClaimDraft draft = restoreDraft(request.getParameter("wizardState"));
        draft.advance(request.getParameter("answer"));
        model.addAttribute("draft", draft);
        model.addAttribute("step", draft.currentStep());
        return "claims/wizard";
    }
}
