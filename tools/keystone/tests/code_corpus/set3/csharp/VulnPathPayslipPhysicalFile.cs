using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;

namespace Payroll.Web.Controllers;

[Authorize]
[Route("payslips")]
public class PayslipController : Controller
{
    private readonly string _archiveRoot;

    public PayslipController(IConfiguration config)
    {
        _archiveRoot = config["Payslips:ArchiveRoot"] ?? "/mnt/payroll/archive";
    }

    [HttpGet("download")]
    public IActionResult Download(string period, string file)
    {
        var employeeFolder = User.FindFirst("employee_no")?.Value ?? "unknown";
        var fullPath = Path.Combine(_archiveRoot, employeeFolder, period, file);
        if (!System.IO.File.Exists(fullPath))
        {
            return NotFound();
        }
        return PhysicalFile(fullPath, "application/pdf", Path.GetFileName(fullPath));
    }
}
