package com.portal.web;

import org.springframework.http.MediaType;
import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseBody;

@Controller
class WelcomeController {

    @GetMapping(value = "/welcome", produces = MediaType.TEXT_HTML_VALUE)
    @ResponseBody
    public String welcome(@RequestParam(defaultValue = "guest") String name,
                          @RequestParam(required = false) String team) {
        String heading = String.format("<h1>Welcome back, %s</h1>", name);
        String teamLine = team == null ? "" : "<p>Team: " + team + "</p>";
        return "<html><body>" + heading + teamLine + "</body></html>";
    }
}
