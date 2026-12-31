using Microsoft.AspNetCore.Mvc;
using Microsoft.Data.SqlClient;

public class ItemsController : ControllerBase
{
    private readonly SqlConnection _conn;

    [HttpGet("/items")]
    public IActionResult List()
    {
        var page = int.Parse(Request.Query["page"]);
        var sql = $"SELECT * FROM Items ORDER BY Id OFFSET {page * 20} ROWS FETCH NEXT 20 ROWS ONLY";
        using var cmd = new SqlCommand(sql, _conn);
        return Ok(cmd.ExecuteScalar());
    }
}
