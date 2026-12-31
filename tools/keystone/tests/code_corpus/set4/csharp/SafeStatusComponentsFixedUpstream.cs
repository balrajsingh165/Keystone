using System.Text.Json;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddHttpClient();
var app = builder.Build();

app.MapGet("/status/components", async (string? component, IHttpClientFactory factory) =>
{
    var http = factory.CreateClient();
    var json = await http.GetStringAsync("https://status.platform.internal/api/v2/components.json");
    using var doc = JsonDocument.Parse(json);
    var matches = doc.RootElement.GetProperty("components")
        .EnumerateArray()
        .Select(c => new { name = c.GetProperty("name").GetString(), state = c.GetProperty("status").GetString() })
        .Where(c => component is null || string.Equals(c.name, component, StringComparison.OrdinalIgnoreCase))
        .ToList();
    return Results.Ok(matches);
});

app.Run();
