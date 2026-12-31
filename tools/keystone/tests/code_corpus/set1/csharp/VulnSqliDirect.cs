using Microsoft.AspNetCore.Mvc;
using Microsoft.Data.SqlClient;

public class UsersController : ControllerBase
{
    private readonly SqlConnection _conn;

    [HttpGet("/users")]
    public IActionResult Get([FromQuery] string name)
    {
        var sql = "SELECT * FROM Users WHERE Name = '" + name + "'";
        using var cmd = new SqlCommand(sql, _conn);
        return Ok(cmd.ExecuteScalar());
    }
}
