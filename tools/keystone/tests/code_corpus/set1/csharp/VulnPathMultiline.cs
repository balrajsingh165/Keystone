using System.IO;
using Microsoft.AspNetCore.Mvc;

public class FilesController : ControllerBase
{
    private readonly string _root = "/srv/uploads";

    [HttpGet("/files")]
    public IActionResult Download()
    {
        var name = Request.Query["name"].ToString();
        var text = System.IO.File.ReadAllText(
            Path.Combine(_root, name));
        return Content(text);
    }
}
