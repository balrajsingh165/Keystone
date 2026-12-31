package com.newsdesk.web;

import java.util.List;
import java.util.Map;
import org.springframework.jdbc.core.namedparam.MapSqlParameterSource;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
class TagLookupController {
    private final NamedParameterJdbcTemplate jdbc;

    TagLookupController(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @GetMapping("/articles/tagged")
    public List<Map<String, Object>> tagged(@RequestParam List<String> tags,
                                            @RequestParam(defaultValue = "published") String state) {
        String sql = "SELECT a.id, a.title FROM articles a JOIN article_tags t ON t.article_id = a.id "
                + "WHERE t.tag IN (:tags) AND a.state = :state";
        MapSqlParameterSource params = new MapSqlParameterSource()
                .addValue("tags", tags)
                .addValue("state", state);
        return jdbc.queryForList(sql, params);
    }
}
