package com.newsdesk.web;

import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
class TagSearchController {
    private final JdbcTemplate jdbc;

    TagSearchController(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @GetMapping("/articles/by-tags")
    public List<Map<String, Object>> byTags(@RequestParam List<String> tags) {
        String inList = tags.stream().map(t -> "'" + t + "'").collect(Collectors.joining(","));
        String sql = "SELECT a.id, a.title FROM articles a JOIN article_tags t ON t.article_id = a.id "
                + "WHERE t.tag IN (" + inList + ")";
        return jdbc.queryForList(sql);
    }
}
