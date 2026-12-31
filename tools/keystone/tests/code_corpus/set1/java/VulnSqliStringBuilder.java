package app;

import java.util.List;
import java.util.Map;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.*;

@RestController
public class VulnSqliStringBuilder {
    private final JdbcTemplate jdbc;

    public VulnSqliStringBuilder(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @GetMapping("/orders")
    public List<Map<String, Object>> orders(@RequestParam String status) {
        StringBuilder sql = new StringBuilder("SELECT * FROM orders WHERE status = '");
        sql.append(status);
        sql.append("'");
        return jdbc.queryForList(sql.toString());
    }
}
