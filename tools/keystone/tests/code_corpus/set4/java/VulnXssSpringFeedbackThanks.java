package example.feedback;

import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;

@Controller
public class VulnXssSpringFeedbackThanks {

    @GetMapping("/feedback/thanks")
    public ResponseEntity<String> thanks(@RequestParam("displayName") String displayName,
                                         @RequestParam(value = "rating", defaultValue = "5") int rating) {
        StringBuilder page = new StringBuilder("<!DOCTYPE html><html><body>");
        page.append("<h2>Thanks, ").append(displayName).append("!</h2>");
        page.append("<p>You rated us ").append(rating).append(" out of 5.</p>");
        page.append("<a href=\"/\">Back to the shop</a></body></html>");
        return ResponseEntity.ok().contentType(MediaType.TEXT_HTML).body(page.toString());
    }
}
