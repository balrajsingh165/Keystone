using Microsoft.AspNetCore.Mvc;

namespace Example.Knowledge;

public class LinkProbe
{
    private readonly HttpClient _http;
    public LinkProbe(HttpClient http) => _http = http;

    public async Task<int> StatusOfAsync(string link, CancellationToken ct)
    {
        using var message = new HttpRequestMessage(HttpMethod.Head, link);
        using var response = await _http.SendAsync(message, ct);
        return (int)response.StatusCode;
    }
}

[ApiController]
public class ArticleLinksController : ControllerBase
{
    private readonly LinkProbe _probe;
    public ArticleLinksController(LinkProbe probe) => _probe = probe;

    [HttpPost("api/articles/check-links")]
    public async Task<IActionResult> Check([FromBody] List<string> links, CancellationToken ct)
    {
        var results = new Dictionary<string, int>();
        foreach (var link in links.Take(20))
        {
            results[link] = await _probe.StatusOfAsync(link, ct);
        }
        return Ok(results);
    }
}
