package internal.audit.web;

import java.time.LocalDate;
import java.util.List;
import java.util.Map;
import org.apache.ibatis.annotations.*;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@Mapper
interface LoginEventMapper {
    @Select("SELECT id, username, source_ip, created_at FROM login_events "
          + "WHERE username = #{username} AND created_at >= #{since} ORDER BY created_at DESC LIMIT #{limit}")
    List<Map<String, Object>> findByUser(@Param("username") String username, @Param("since") LocalDate since,
                                         @Param("limit") int limit);
}

@RestController
class LoginHistoryController {
    private final LoginEventMapper events;

    LoginHistoryController(LoginEventMapper events) {
        this.events = events;
    }

    @GetMapping("/api/audit/logins")
    public List<Map<String, Object>> byUser(@RequestParam String username,
            @RequestParam(defaultValue = "2000-01-01") @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate since,
            @RequestParam(defaultValue = "100") int limit) {
        return events.findByUser(username.trim(), since, Math.max(1, Math.min(limit, 500)));
    }
}
