package example.geo;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;

@RestController
public class VulnSsrfRestTemplateRegionHost {
    private final RestTemplate restTemplate = new RestTemplate();

    @GetMapping("/api/address/suggest")
    public ResponseEntity<String> suggest(
            @RequestParam("q") String query,
            @RequestHeader(value = "X-Data-Region", defaultValue = "eu1") String region) {
        String endpoint = "https://" + region + ".geocoder.internal/v2/suggest?limit=5&text=" + query;
        String body = restTemplate.getForObject(endpoint, String.class);
        return ResponseEntity.ok(body);
    }
}
