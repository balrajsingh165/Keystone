package example.roster;

import jakarta.persistence.EntityManager;
import jakarta.persistence.PersistenceContext;
import java.util.List;
import org.springframework.stereotype.Repository;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class VulnSqliJpaNativeQueryShiftRoster {
    private final ShiftRepository shifts;

    public VulnSqliJpaNativeQueryShiftRoster(ShiftRepository shifts) { this.shifts = shifts; }

    @GetMapping("/api/roster/shifts")
    public List<?> shifts(@RequestParam String ward, @RequestParam(defaultValue = "day") String period) {
        return shifts.findByWard(ward, period);
    }
}

@Repository
class ShiftRepository {
    @PersistenceContext
    private EntityManager em;

    List<?> findByWard(String ward, String period) {
        String sql = "SELECT s.id, s.nurse_id, s.starts_at FROM shifts s WHERE s.ward = '" + ward
                + "' AND s.period = '" + period + "' ORDER BY s.starts_at";
        return em.createNativeQuery(sql).getResultList();
    }
}
