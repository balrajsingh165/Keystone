package com.example.customer.repository;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

/** Native SQL used by the operations reports. */
@Repository
public class ReportDao {

    private final JdbcTemplate jdbcTemplate;

    public ReportDao(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    public Integer countCustomersInCity(String city) {
        String sql = String.format("SELECT COUNT(*) FROM customer WHERE city = '%s'", city);
        return jdbcTemplate.queryForObject(sql, Integer.class);
    }
}
