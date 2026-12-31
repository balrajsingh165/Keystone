using Microsoft.AspNetCore.Mvc;

namespace Procurement.Api.Controllers;

public class CatalogPullRequest
{
    public int SupplierId { get; set; }
    public string CatalogUrl { get; set; } = "";
}

[ApiController]
[Route("api/suppliers/catalog")]
public class SupplierCatalogController : ControllerBase
{
    private readonly IHttpClientFactory _clients;
    private readonly ICatalogParser _parser;

    public SupplierCatalogController(IHttpClientFactory clients, ICatalogParser parser)
    {
        _clients = clients;
        _parser = parser;
    }

    [HttpPost("pull")]
    public async Task<IActionResult> Pull([FromBody] CatalogPullRequest request, CancellationToken ct)
    {
        var client = _clients.CreateClient("supplier-feeds");
        using var response = await client.GetAsync(new Uri(request.CatalogUrl), HttpCompletionOption.ResponseHeadersRead, ct);
        var body = await response.Content.ReadAsStringAsync(ct);
        var items = _parser.Parse(body);
        return Ok(new { request.SupplierId, imported = items.Count, status = (int)response.StatusCode, preview = body[..Math.Min(body.Length, 300)] });
    }
}
