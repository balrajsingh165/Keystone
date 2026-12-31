using System.Net.Http;
using Microsoft.AspNetCore.Builder;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddHttpClient();
var app = builder.Build();

app.MapGet("/proxy", async (string url, HttpClient http) =>
{
    var body = await http.GetStringAsync(url);
    return Results.Text(body);
});

app.Run();
