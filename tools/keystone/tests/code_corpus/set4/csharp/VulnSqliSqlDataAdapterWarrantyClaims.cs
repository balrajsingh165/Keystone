using System.Data;
using Microsoft.AspNetCore.Mvc;
using Microsoft.Data.SqlClient;

namespace Example.Warranty;

public class ClaimRepository
{
    private readonly string _connectionString;

    public ClaimRepository(IConfiguration config) => _connectionString = config.GetConnectionString("Warranty")!;

    public DataTable FindBySerial(string serial, string state)
    {
        var table = new DataTable();
        using var conn = new SqlConnection(_connectionString);
        using var adapter = new SqlDataAdapter(
            $"SELECT ClaimId, Serial, State, OpenedOn FROM dbo.Claims WHERE Serial = '{serial}' AND State = '{state}'",
            conn);
        adapter.Fill(table);
        return table;
    }
}

[ApiController]
[Route("api/claims")]
public class ClaimsController : ControllerBase
{
    private readonly ClaimRepository _claims;
    public ClaimsController(ClaimRepository claims) => _claims = claims;

    [HttpGet]
    public IActionResult Get([FromQuery] string serial, [FromQuery] string state = "Open") =>
        Ok(new { count = _claims.FindBySerial(serial, state).Rows.Count });
}
