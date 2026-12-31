using Microsoft.AspNetCore.Mvc;

namespace Reader.Controllers;

[ApiController]
[Route("api/feeds")]
public class FeedsController : ControllerBase
{
    private readonly HttpClient _http;

    public FeedsController(IHttpClientFactory factory) => _http = factory.CreateClient();

    private Task<string> DownloadAsync(Uri location) => _http.GetStringAsync(location);

    [HttpGet("preview")]
    public async Task<IActionResult> Preview([FromQuery] string feed)
    {
        if (!Uri.TryCreate(feed, UriKind.Absolute, out var feedUri))
        {
            return BadRequest("feed must be an absolute URL");
        }
        var xml = await DownloadAsync(feedUri);
        return Content(xml, "application/xml");
    }
}
