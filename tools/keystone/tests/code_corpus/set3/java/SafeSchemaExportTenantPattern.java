package internal.tenancy.admin;

import java.io.File;
import java.io.IOException;
import java.util.Map;
import java.util.regex.Pattern;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/admin/tenants")
class TenantExportController {
    private static final Pattern TENANT_SCHEMA = Pattern.compile("[a-z][a-z0-9_]{2,30}");
    private static final String EXPORT_DIR = "/var/backups/tenants";

    @PostMapping("/{tenant}/export")
    public ResponseEntity<Map<String, Object>> exportSchema(@PathVariable String tenant)
            throws IOException, InterruptedException {
        if (!TENANT_SCHEMA.matcher(tenant).matches()) {
            return ResponseEntity.badRequest().body(Map.of("error", "invalid tenant"));
        }
        File target = new File(EXPORT_DIR, tenant + "-" + System.currentTimeMillis() + ".dump");
        Process process = new ProcessBuilder("pg_dump", "--schema=" + tenant, "--format=custom",
                "--file=" + target.getPath(), "appdb")
                .redirectErrorStream(true)
                .start();
        int exit = process.waitFor();
        return ResponseEntity.status(exit == 0 ? 201 : 500).body(Map.of("file", target.getName(), "exitCode", exit));
    }
}
