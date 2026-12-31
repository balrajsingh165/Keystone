using System.Diagnostics;
using System.Text.RegularExpressions;
using Microsoft.AspNetCore.Mvc;

namespace Example.Billing;

[ApiController]
[Route("api/invoices")]
public class InvoiceTextController : ControllerBase
{
    private static readonly Regex StorageKey = new(@"^[a-f0-9]{32}\z", RegexOptions.Compiled);

    [HttpGet("{key}/text")]
    public async Task<IActionResult> ExtractText(string key, [FromQuery] bool layout = false)
    {
        if (!StorageKey.IsMatch(key)) return BadRequest("invalid storage key");
        var psi = new ProcessStartInfo("pdftotext") { RedirectStandardOutput = true, UseShellExecute = false };
        if (layout) psi.ArgumentList.Add("-layout");
        psi.ArgumentList.Add(Path.Combine("/var/lib/billing/pdf", key + ".pdf"));
        psi.ArgumentList.Add("-");
        using var process = Process.Start(psi)!;
        var text = await process.StandardOutput.ReadToEndAsync();
        await process.WaitForExitAsync();
        return Content(text, "text/plain");
    }
}
