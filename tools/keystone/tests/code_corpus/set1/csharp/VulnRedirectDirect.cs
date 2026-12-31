using Microsoft.AspNetCore.Mvc;

public class LoginController : Controller
{
    [HttpGet("/login/done")]
    public IActionResult Done([FromQuery] string returnUrl)
    {
        return Redirect(returnUrl);
    }
}
