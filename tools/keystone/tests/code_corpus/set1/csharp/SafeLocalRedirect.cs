using Microsoft.AspNetCore.Mvc;

public class LoginController : Controller
{
    [HttpGet("/login/done")]
    public IActionResult Done([FromQuery] string returnUrl)
    {
        if (string.IsNullOrEmpty(returnUrl))
        {
            return Redirect("/home");
        }
        return LocalRedirect(returnUrl);
    }
}
