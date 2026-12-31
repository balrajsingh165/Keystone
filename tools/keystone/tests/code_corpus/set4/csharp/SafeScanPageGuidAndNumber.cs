using Microsoft.AspNetCore.Mvc;

namespace Example.Mailroom;

[ApiController]
[Route("api/scans")]
public class ScanPagesController : ControllerBase
{
    private const string ScanRoot = "/var/lib/mailroom/scans";

    [HttpGet("{batch}/pages/{page}")]
    public IActionResult GetPage(string batch, string page)
    {
        if (!Guid.TryParseExact(batch, "D", out var batchId) || !int.TryParse(page, out var pageNo) || pageNo < 1)
        {
            return BadRequest();
        }
        var path = Path.Combine(ScanRoot, batchId.ToString("D"), $"page-{pageNo:D4}.png");
        if (!System.IO.File.Exists(path))
        {
            return NotFound();
        }
        return PhysicalFile(path, "image/png");
    }
}
