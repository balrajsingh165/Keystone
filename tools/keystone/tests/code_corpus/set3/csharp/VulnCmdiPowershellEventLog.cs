using System.Diagnostics;
using Microsoft.AspNetCore.Mvc;

namespace OpsConsole.Controllers;

[ApiController]
[Route("ops/eventlog")]
public class EventLogController : ControllerBase
{
    [HttpGet]
    public async Task<IActionResult> Recent([FromQuery] string log = "Application", [FromQuery] string source = "", [FromQuery] int take = 50)
    {
        var filter = string.IsNullOrEmpty(source) ? "" : $" -Source '{source}'";
        var startInfo = new ProcessStartInfo
        {
            FileName = "powershell.exe",
            Arguments = $"-NoProfile -Command \"Get-EventLog -LogName {log}{filter} -Newest {take} | ConvertTo-Json\"",
            RedirectStandardOutput = true,
            UseShellExecute = false,
            CreateNoWindow = true,
        };

        using var process = Process.Start(startInfo)!;
        var json = await process.StandardOutput.ReadToEndAsync();
        await process.WaitForExitAsync();
        return Content(json, "application/json");
    }
}
