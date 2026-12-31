using Microsoft.AspNetCore.Mvc;

public class HelloController : ControllerBase
{
    [HttpGet("/hello")]
    public IActionResult Hello()
    {
        var name = Request.Query["name"];
        return Content("<h1>Hello " + name + "</h1>", "text/html");
    }
}
