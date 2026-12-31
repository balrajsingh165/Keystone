package internal.audit.web;

import java.util.List;
import java.util.Map;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@Mapper
interface AuditEntryMapper {
    @Select("SELECT id, actor, action, created_at FROM audit_entries "
          + "WHERE actor = '${actor}' AND created_at >= #{since} ORDER BY created_at DESC LIMIT 500")
    List<Map<String, Object>> findByActor(@Param("actor") String actor, @Param("since") String since);
}

@RestController
class AuditTrailController {
    private final AuditEntryMapper entries;

    AuditTrailController(AuditEntryMapper entries) {
        this.entries = entries;
    }

    @GetMapping("/api/audit/entries")
    public List<Map<String, Object>> byActor(@RequestParam String actor,
                                             @RequestParam(defaultValue = "1970-01-01") String since) {
        return entries.findByActor(actor.trim(), since);
    }
}
