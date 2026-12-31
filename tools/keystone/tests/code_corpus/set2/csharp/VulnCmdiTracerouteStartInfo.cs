using System.Diagnostics;

var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();

app.MapGet("/tools/traceroute", async (string host, int? hops) =>
{
    var startInfo = new ProcessStartInfo
    {
        FileName = "/bin/bash",
        Arguments = $"-c \"traceroute -m {hops ?? 15} {host}\"",
        RedirectStandardOutput = true,
        UseShellExecute = false,
    };
    using var process = Process.Start(startInfo)!;
    var output = await process.StandardOutput.ReadToEndAsync();
    await process.WaitForExitAsync();
    return Results.Text(output);
});

app.Run();
