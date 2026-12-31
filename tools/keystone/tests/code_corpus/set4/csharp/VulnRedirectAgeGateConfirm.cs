using Microsoft.AspNetCore.Mvc;

namespace Example.Storefront;

public class AgeGateController : Controller
{
    [HttpGet("/age-gate/confirm")]
    public IActionResult Confirm([FromQuery] int birthYear, [FromQuery] string? next)
    {
        if (DateTime.UtcNow.Year - birthYear < 18)
        {
            return View("Denied");
        }
        Response.Cookies.Append("age_ok", "1", new CookieOptions
        {
            HttpOnly = true,
            Secure = true,
            MaxAge = TimeSpan.FromDays(30),
        });
        var destination = string.IsNullOrWhiteSpace(next) ? "/" : next;
        Response.Redirect(destination);
        return new EmptyResult();
    }
}
