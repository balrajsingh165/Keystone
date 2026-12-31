using System.Net;
using System.Text;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddSingleton<ArticleIndex>();
var app = builder.Build();

app.MapGet("/kb/search", (string? q, ArticleIndex index) =>
{
    var term = q ?? string.Empty;
    var page = new StringBuilder("<html><body>");
    page.Append("<h2>Articles matching \"").Append(term).Append("\"</h2><ul>");
    foreach (var article in index.Find(term))
    {
        page.Append("<li>").Append(WebUtility.HtmlEncode(article.Title)).Append("</li>");
    }
    page.Append("</ul></body></html>");
    return Results.Content(page.ToString(), "text/html");
});

app.Run();
