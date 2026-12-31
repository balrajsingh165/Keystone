using Microsoft.AspNetCore.Mvc;
using Microsoft.Data.SqlClient;

public class UsersController : ControllerBase
{
    private readonly SqlConnection _conn;

    [HttpGet("/users")]
    public IActionResult Get([FromQuery] string name)
    {
        using var cmd = new SqlCommand("SELECT * FROM Users WHERE Name = @name", _conn);
        cmd.Parameters.AddWithValue("@name", name);
        return Ok(cmd.ExecuteScalar());
    }
}
