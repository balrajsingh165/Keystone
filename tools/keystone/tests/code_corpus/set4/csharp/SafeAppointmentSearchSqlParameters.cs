using System.Data;
using Microsoft.AspNetCore.Mvc;
using Microsoft.Data.SqlClient;

namespace Example.Workshop;

[ApiController]
[Route("api/appointments")]
public class AppointmentsController : ControllerBase
{
    private readonly string _cs;
    public AppointmentsController(IConfiguration config) => _cs = config.GetConnectionString("Workshop")!;

    [HttpGet]
    public async Task<IActionResult> Search([FromQuery] string plate, [FromQuery] string page = "1")
    {
        if (!int.TryParse(page, out var pageNo) || pageNo < 1) return BadRequest("page must be a positive number");
        const string sql = @"SELECT AppointmentId, Plate, SlotStart FROM dbo.Appointments
                             WHERE Plate LIKE @plate + '%' ORDER BY SlotStart DESC
                             OFFSET @skip ROWS FETCH NEXT 25 ROWS ONLY";
        await using var conn = new SqlConnection(_cs);
        await using var cmd = new SqlCommand(sql, conn);
        cmd.Parameters.Add("@plate", SqlDbType.NVarChar, 16).Value = plate;
        cmd.Parameters.Add("@skip", SqlDbType.Int).Value = (pageNo - 1) * 25;
        await conn.OpenAsync();
        var ids = new List<int>();
        await using var reader = await cmd.ExecuteReaderAsync();
        while (await reader.ReadAsync()) ids.Add(reader.GetInt32(0));
        return Ok(ids);
    }
}
