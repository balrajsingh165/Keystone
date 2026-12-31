using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace Loyalty.Api.Controllers;

public record TierChange(string Tier, string Note);

[ApiController]
[Route("api/members")]
public class MemberTierController : ControllerBase
{
    private readonly LoyaltyDbContext _db;

    public MemberTierController(LoyaltyDbContext db) => _db = db;

    [HttpPut("{memberId:int}/tier")]
    public async Task<IActionResult> ChangeTier(int memberId, [FromBody] TierChange change)
    {
        var affected = await _db.Database.ExecuteSqlRawAsync(
            $"UPDATE members SET tier = '{change.Tier}', tier_note = '{change.Note}', tier_changed_at = SYSUTCDATETIME() WHERE id = {memberId}");

        if (affected == 0)
        {
            return NotFound();
        }
        return Ok(new { memberId, tier = change.Tier });
    }
}
