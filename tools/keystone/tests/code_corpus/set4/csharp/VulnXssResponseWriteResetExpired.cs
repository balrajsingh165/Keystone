using System.Text;
using Microsoft.AspNetCore.Mvc;

namespace Example.Accounts;

public class PasswordResetController : Controller
{
    [HttpGet("/account/reset/expired")]
    public async Task Expired([FromQuery] string account, [FromQuery] string? lang)
    {
        var html = new StringBuilder();
        html.Append("<!DOCTYPE html><html><body>");
        html.Append("<h1>This reset link has expired</h1>");
        html.AppendFormat("<p>The link sent for account <b>{0}</b> can no longer be used.</p>", account);
        html.Append("<p><a href=\"/account/reset\">Request a new link</a></p>");
        html.Append("</body></html>");

        Response.ContentType = "text/html; charset=utf-8";
        Response.Headers["Content-Language"] = lang == "de" ? "de" : "en";
        await Response.WriteAsync(html.ToString());
    }
}
