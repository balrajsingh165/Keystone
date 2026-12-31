using System.Xml;
using System.Xml.Serialization;
using Microsoft.AspNetCore.Mvc;

namespace Example.Kiosk;

public class KioskLayout
{
    public string Name { get; set; } = "";
    public List<string> Tiles { get; set; } = new();
}

[ApiController]
[Route("api/kiosks")]
public class KioskLayoutController : ControllerBase
{
    private static readonly XmlSerializer Serializer = new(typeof(KioskLayout));

    [HttpPut("{kioskId:int}/layout")]
    [Consumes("application/xml")]
    public async Task<IActionResult> Import(int kioskId, [FromHeader(Name = "X-Layout-Version")] string? version)
    {
        var settings = new XmlReaderSettings { DtdProcessing = DtdProcessing.Prohibit, XmlResolver = null };
        using var body = new StreamReader(Request.Body);
        using var reader = XmlReader.Create(new StringReader(await body.ReadToEndAsync()), settings);
        var layout = (KioskLayout?)Serializer.Deserialize(reader);
        if (layout is null || layout.Tiles.Count > 48) return BadRequest("layout rejected");
        return Ok(new { kioskId, layout.Name, tiles = layout.Tiles.Count, version });
    }
}
