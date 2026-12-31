using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.Cookies;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddAuthentication(CookieAuthenticationDefaults.AuthenticationScheme).AddCookie();
builder.Services.AddScoped<IAccountService, AccountService>();
var app = builder.Build();

app.MapPost("/account/sign-in", async (HttpContext http, SignInForm form, IAccountService accounts) =>
{
    var principal = await accounts.ValidateAsync(form.UserName, form.Password);
    if (principal is null)
    {
        return Results.Unauthorized();
    }
    await http.SignInAsync(CookieAuthenticationDefaults.AuthenticationScheme, principal);
    var returnUrl = http.Request.Query["returnUrl"].ToString();
    var target = string.IsNullOrEmpty(returnUrl) ? "/home" : returnUrl;
    return Results.Redirect(target);
});

app.Run();
