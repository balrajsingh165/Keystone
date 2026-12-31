using System.Xml.Serialization;
using Microsoft.AspNetCore.Mvc;

namespace Example.Reporting;

public interface IWidgetStateStore { Task SaveAsync(string widgetId, object state); }

[ApiController]
[Route("api/widgets")]
public class WidgetStateController : ControllerBase
{
    private readonly IWidgetStateStore _store;
    public WidgetStateController(IWidgetStateStore store) => _store = store;

    [HttpPut("{widgetId}/state")]
    [Consumes("application/xml")]
    public async Task<IActionResult> Restore(string widgetId, [FromHeader(Name = "X-State-Type")] string stateType)
    {
        var type = Type.GetType(stateType, throwOnError: false);
        if (type is null)
        {
            return BadRequest("unknown state type");
        }
        using var reader = new StreamReader(Request.Body);
        var xml = await reader.ReadToEndAsync();
        var serializer = new XmlSerializer(type);
        var state = serializer.Deserialize(new StringReader(xml));
        await _store.SaveAsync(widgetId, state!);
        return NoContent();
    }
}
