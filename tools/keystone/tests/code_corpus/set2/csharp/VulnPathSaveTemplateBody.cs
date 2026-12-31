using Microsoft.AspNetCore.Mvc;

namespace Mailer.Controllers;

public record TemplateUpload(string FileName, string Content);

[ApiController]
[Route("api/templates")]
public class TemplatesController : ControllerBase
{
    private const string TemplateRoot = "/var/app/mail-templates";

    [HttpPost]
    public async Task<IActionResult> Save([FromBody] TemplateUpload upload)
    {
        var destination = Path.Combine(TemplateRoot, upload.FileName);
        await System.IO.File.WriteAllTextAsync(destination, upload.Content);
        return Created($"/api/templates/{Uri.EscapeDataString(upload.FileName)}", null);
    }
}
