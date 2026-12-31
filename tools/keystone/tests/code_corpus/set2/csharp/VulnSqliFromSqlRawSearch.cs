using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace Storefront.Controllers;

[ApiController]
[Route("api/suppliers")]
public class SuppliersController : ControllerBase
{
    private readonly CatalogContext _db;

    public SuppliersController(CatalogContext db) => _db = db;

    [HttpGet("search")]
    public async Task<IActionResult> Search([FromQuery] string country, [FromQuery] string? tier)
    {
        var sql = $"SELECT * FROM Suppliers WHERE Country = '{country}'";
        if (!string.IsNullOrEmpty(tier))
        {
            sql += " AND Tier = '" + tier + "'";
        }
        var suppliers = await _db.Suppliers.FromSqlRaw(sql).ToListAsync();
        return Ok(suppliers);
    }
}
