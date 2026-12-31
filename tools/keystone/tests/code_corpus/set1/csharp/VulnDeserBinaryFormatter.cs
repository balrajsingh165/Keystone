using System.Runtime.Serialization.Formatters.Binary;
using Microsoft.AspNetCore.Mvc;

public class ImportController : ControllerBase
{
    [HttpPost("/import")]
    public IActionResult Import()
    {
        var formatter = new BinaryFormatter();
        var order = formatter.Deserialize(Request.Body);
        return Ok(order.ToString());
    }
}
