using Microsoft.AspNetCore.Mvc;

namespace Mailer.Controllers;

[ApiController]
[Route("api/template-files")]
public class TemplateFilesController : ControllerBase
{
    private static readonly string TemplateRoot = Path.GetFullPath("/var/app/mail-templates");

    [HttpGet]
    public IActionResult Get([FromQuery] string name)
    {
        var fullPath = Path.GetFullPath(Path.Combine(TemplateRoot, name));
        if (!fullPath.StartsWith(TemplateRoot + Path.DirectorySeparatorChar, StringComparison.Ordinal))
        {
            return BadRequest();
        }
        if (!System.IO.File.Exists(fullPath))
        {
            return NotFound();
        }
        return PhysicalFile(fullPath, "text/plain");
    }
}
