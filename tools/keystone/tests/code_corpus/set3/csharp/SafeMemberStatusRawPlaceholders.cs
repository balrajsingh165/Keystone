using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace Loyalty.Api.Controllers;

public record StatusChange(string Status, string? Note);

[ApiController]
[Route("api/members")]
public class MemberStatusController : ControllerBase
{
    private readonly LoyaltyDbContext _db;

    public MemberStatusController(LoyaltyDbContext db) => _db = db;

    [HttpPut("{memberId:int}/status")]
    public async Task<IActionResult> ChangeStatus(int memberId, [FromBody] StatusChange change)
    {
        var affected = await _db.Database.ExecuteSqlRawAsync(
            "UPDATE members SET status = {0}, status_note = {1}, status_changed_at = SYSUTCDATETIME() WHERE id = {2}",
            change.Status, change.Note ?? "", memberId);

        if (affected == 0)
        {
            return NotFound();
        }
        return Ok(new { memberId, status = change.Status });
    }
}
