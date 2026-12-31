using System.IO;
using Microsoft.AspNetCore.Mvc;

public class HelloController : ControllerBase
{
    [HttpGet("/hello")]
    public IActionResult Hello([FromQuery] string name) => Ok(new { name });

    // Called by the scheduler with paths from the application configuration.
    private void Archive(string name)
    {
        File.Delete(name);
    }
}
