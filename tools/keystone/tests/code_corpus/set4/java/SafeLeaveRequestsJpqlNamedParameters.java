package example.leave;

import jakarta.persistence.EntityManager;
import jakarta.persistence.PersistenceContext;
import java.util.List;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class SafeLeaveRequestsJpqlNamedParameters {
    @PersistenceContext
    private EntityManager em;

    @GetMapping("/api/leave/requests")
    public List<?> requests(@RequestParam String team, @RequestParam(defaultValue = "PENDING") String status,
                            @RequestParam(defaultValue = "20") int size) {
        String jpql = "SELECT r FROM LeaveRequest r WHERE r.team.code = :team AND r.statusCode = :status "
                + "ORDER BY r.submittedAt DESC";
        return em.createQuery(jpql)
                .setParameter("team", team)
                .setParameter("status", status)
                .setMaxResults(Math.min(Math.max(size, 1), 100))
                .getResultList();
    }
}
