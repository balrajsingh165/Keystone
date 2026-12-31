package example.geo;

import java.net.URI;
import java.util.Set;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.util.UriComponentsBuilder;

@RestController
public class SafePostcodeCheckRegionAllowlist {
    private static final Set<String> REGIONS = Set.of("eu1", "us1", "ap1");
    private final RestTemplate restTemplate = new RestTemplate();

    @GetMapping("/api/postcode/check")
    public ResponseEntity<String> check(@RequestParam String code, @RequestParam(defaultValue = "eu1") String region) {
        if (!REGIONS.contains(region)) {
            return ResponseEntity.badRequest().body("unknown region");
        }
        URI uri = UriComponentsBuilder.fromHttpUrl("https://" + region + ".postal.internal/v1/validate")
                .queryParam("code", code)
                .build()
                .encode()
                .toUri();
        return ResponseEntity.ok(restTemplate.getForObject(uri, String.class));
    }
}
