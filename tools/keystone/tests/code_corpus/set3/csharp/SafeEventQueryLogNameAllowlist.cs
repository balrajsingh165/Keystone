using System.Diagnostics;
using Microsoft.AspNetCore.Mvc;

namespace OpsConsole.Controllers;

[ApiController]
[Route("ops/events")]
public class EventQueryController : ControllerBase
{
    private static readonly HashSet<string> KnownLogs = new(StringComparer.OrdinalIgnoreCase) { "Application", "System", "Setup" };

    [HttpGet]
    public async Task<IActionResult> Recent([FromQuery] string log = "Application", [FromQuery] int take = 50)
    {
        if (!KnownLogs.TryGetValue(log, out var logName))
        {
            return BadRequest(new { error = "unknown log" });
        }

        var startInfo = new ProcessStartInfo("wevtutil.exe") { RedirectStandardOutput = true, UseShellExecute = false, CreateNoWindow = true };
        startInfo.ArgumentList.Add("qe");
        startInfo.ArgumentList.Add(logName);
        startInfo.ArgumentList.Add($"/c:{Math.Clamp(take, 1, 200)}");
        startInfo.ArgumentList.Add("/f:text");

        using var process = Process.Start(startInfo)!;
        var text = await process.StandardOutput.ReadToEndAsync();
        await process.WaitForExitAsync();
        return Content(text, "text/plain");
    }
}
