using System.Diagnostics;
using Microsoft.AspNetCore.Mvc;

namespace Operations.Controllers;

[ApiController]
[Route("api/system")]
public class SystemController : ControllerBase
{
    [HttpGet("disk")]
    public async Task<IActionResult> Disk([FromQuery] string? label, [FromQuery] string? format)
    {
        var startInfo = new ProcessStartInfo("df", "-h /var/app/data")
        {
            RedirectStandardOutput = true,
            UseShellExecute = false,
        };
        using var process = Process.Start(startInfo)!;
        var output = await process.StandardOutput.ReadToEndAsync();
        await process.WaitForExitAsync();
        if (format == "text")
        {
            return Content(output, "text/plain");
        }
        return Ok(new { label, lines = output.Split('\n', StringSplitOptions.RemoveEmptyEntries) });
    }
}
