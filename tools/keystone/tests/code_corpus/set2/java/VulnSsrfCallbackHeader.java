package com.jobrunner.web;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RestController;

@RestController
class JobController {
    private final HttpClient client = HttpClient.newHttpClient();

    @PostMapping("/jobs")
    public String submit(@RequestHeader("X-Callback-Url") String callbackUrl,
                         @RequestBody String payload) throws Exception {
        String jobId = Long.toHexString(System.nanoTime());
        URI notify = URI.create(callbackUrl + "?job=" + jobId);
        HttpRequest request = HttpRequest.newBuilder(notify)
                .POST(HttpRequest.BodyPublishers.ofString(payload))
                .build();
        HttpResponse<String> response = client.send(request, HttpResponse.BodyHandlers.ofString());
        return jobId + ":" + response.statusCode();
    }
}
