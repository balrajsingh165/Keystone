using Microsoft.AspNetCore.Mvc;
using Newtonsoft.Json;

namespace Automation.Controllers;

[ApiController]
[Route("api/workflows")]
public class WorkflowImportController : ControllerBase
{
    private static readonly JsonSerializerSettings Settings = new()
    {
        TypeNameHandling = TypeNameHandling.All,
    };

    [HttpPost("import")]
    public async Task<IActionResult> Import()
    {
        using var reader = new StreamReader(Request.Body);
        var json = await reader.ReadToEndAsync();
        var workflow = JsonConvert.DeserializeObject<object>(json, Settings);
        return Ok(new { imported = workflow?.GetType().Name });
    }
}
