using System.Text.Encodings.Web;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddSingleton<ArticleIndex>();
var app = builder.Build();

app.MapGet("/kb/lookup", (string? q, ArticleIndex index) =>
{
    var raw = q ?? string.Empty;
    var count = index.Find(raw).Count;
    var term = HtmlEncoder.Default.Encode(raw);
    var html = $"<html><body><h2>Articles matching \"{term}\"</h2><p>{count} found</p></body></html>";
    return Results.Content(html, "text/html");
});

app.Run();
