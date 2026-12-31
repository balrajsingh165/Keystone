using System.Diagnostics;
using Microsoft.AspNetCore.Mvc;

public class PingController : ControllerBase
{
    [HttpGet("/ping")]
    public string Ping([FromQuery] string host) => Run(host);

    private string Run(string target)
    {
        var info = new ProcessStartInfo("cmd.exe", "/c ping " + target);
        info.RedirectStandardOutput = true;
        using var process = Process.Start(info);
        return process.StandardOutput.ReadToEnd();
    }
}
