using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

public class RenameController : ControllerBase
{
    private readonly AppDb _db;

    [HttpPost("/users/rename")]
    public IActionResult Rename([FromQuery] int id, [FromQuery] string name)
    {
        _db.Database.ExecuteSqlInterpolated($"UPDATE Users SET Name = {name} WHERE Id = {id}");
        return NoContent();
    }
}
