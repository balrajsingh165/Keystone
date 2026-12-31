package internal.helpdesk.routing;

import groovy.lang.Binding;
import groovy.lang.GroovyShell;
import java.util.Map;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

@RestController
class RoutingRulePreviewController {

    record RulePreview(String expression, Map<String, Object> ticket) {}

    @PostMapping("/api/routing-rules/preview")
    public Map<String, Object> preview(@RequestBody RulePreview preview) {
        Binding binding = new Binding();
        binding.setVariable("ticket", preview.ticket());
        binding.setVariable("businessHours", BusinessCalendar.isOpenNow());
        Object queue = new GroovyShell(binding).evaluate(preview.expression());
        return Map.of("queue", String.valueOf(queue));
    }
}
