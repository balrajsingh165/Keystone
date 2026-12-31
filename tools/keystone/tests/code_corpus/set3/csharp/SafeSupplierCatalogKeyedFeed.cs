using Microsoft.AspNetCore.Mvc;

namespace Procurement.Api.Controllers;

public record CatalogRefreshRequest(string SupplierKey, string? Category);

[ApiController]
[Route("api/suppliers/catalog")]
public class SupplierCatalogRefreshController : ControllerBase
{
    private static readonly Dictionary<string, Uri> Feeds = new(StringComparer.OrdinalIgnoreCase)
    {
        ["brightforge"] = new Uri("https://feeds.brightforge-supply.example/catalog/v2.json"),
        ["tallpine"] = new Uri("https://b2b.tallpine-tools.example/export/catalog.json"),
    };
    private readonly IHttpClientFactory _clients;
    private readonly ICatalogParser _parser;

    public SupplierCatalogRefreshController(IHttpClientFactory clients, ICatalogParser parser) => (_clients, _parser) = (clients, parser);

    [HttpPost("refresh")]
    public async Task<IActionResult> Refresh([FromBody] CatalogRefreshRequest request, CancellationToken ct)
    {
        if (!Feeds.TryGetValue(request.SupplierKey ?? "", out var feed))
        {
            return NotFound(new { error = "unknown supplier" });
        }
        var client = _clients.CreateClient("supplier-feeds");
        var body = await client.GetStringAsync(feed, ct);
        var items = _parser.Parse(body).Where(i => request.Category is null || i.Category == request.Category).ToList();
        return Ok(new { supplier = request.SupplierKey, imported = items.Count });
    }
}
