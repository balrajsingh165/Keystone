using Microsoft.AspNetCore.Mvc;
using Newtonsoft.Json;

namespace Automation.Controllers;

public class WorkflowDefinition
{
    public string Name { get; set; } = "";
    public List<string> Steps { get; set; } = new();
}

[ApiController]
[Route("api/workflows")]
public class WorkflowUploadController : ControllerBase
{
    [HttpPost("upload")]
    public async Task<IActionResult> Upload()
    {
        using var reader = new StreamReader(Request.Body);
        var json = await reader.ReadToEndAsync();
        var workflow = JsonConvert.DeserializeObject<WorkflowDefinition>(json);
        if (workflow is null || workflow.Steps.Count == 0)
        {
            return BadRequest("workflow has no steps");
        }
        return Ok(new { imported = workflow.Name, steps = workflow.Steps.Count });
    }
}
