using System.Diagnostics;
using Microsoft.AspNetCore.Mvc;

namespace Example.Imports;

public record ExtractRequest(string Archive, string? Password);

[ApiController]
[Route("imports")]
public class ArchiveController : ControllerBase
{
    private const string DropFolder = "/srv/imports/drop";

    [HttpPost("extract")]
    public async Task<IActionResult> Extract([FromBody] ExtractRequest request)
    {
        var passwordSwitch = string.IsNullOrEmpty(request.Password) ? "" : $"-p{request.Password} ";
        var script = $"7z x {passwordSwitch}-o{DropFolder}/out {DropFolder}/{request.Archive}";
        using var process = Process.Start("/bin/bash", $"-c \"{script}\"");
        await process.WaitForExitAsync();
        return process.ExitCode == 0 ? Ok(new { extracted = true }) : StatusCode(500, new { extracted = false });
    }
}
