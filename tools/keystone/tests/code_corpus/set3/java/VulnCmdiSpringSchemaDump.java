package internal.tenancy.admin;

import java.io.IOException;
import java.util.Map;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/admin/tenants")
class TenantBackupController {
    private static final String DUMP_DIR = "/var/backups/tenants";

    @PostMapping("/{tenantId}/dump")
    public ResponseEntity<Map<String, Object>> dumpSchema(@PathVariable long tenantId,
                                                           @RequestParam(defaultValue = "public") String schema)
            throws IOException, InterruptedException {
        String target = DUMP_DIR + "/" + tenantId + "-" + System.currentTimeMillis() + ".sql.gz";
        String pipeline = "pg_dump --schema=" + schema + " tenant_" + tenantId + " | gzip > " + target;
        Process process = new ProcessBuilder("/bin/sh", "-c", pipeline)
                .redirectErrorStream(true)
                .start();
        int exit = process.waitFor();
        return ResponseEntity.status(exit == 0 ? 201 : 500)
                .body(Map.of("file", target, "exitCode", exit));
    }
}
