using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;

namespace Payroll.Web.Controllers;

[Authorize]
[Route("payslips")]
public class PayslipGuideController : Controller
{
    private readonly IWebHostEnvironment _env;
    private readonly IDownloadAudit _audit;

    public PayslipGuideController(IWebHostEnvironment env, IDownloadAudit audit)
    {
        _env = env;
        _audit = audit;
    }

    [HttpGet("guide")]
    public async Task<IActionResult> Guide(string? period, string? lang)
    {
        var employeeNo = User.FindFirst("employee_no")?.Value ?? "unknown";
        await _audit.RecordAsync(employeeNo, "payslip-guide", period, lang);

        var guidePath = Path.Combine(_env.ContentRootPath, "Documents", "payslip-guide.pdf");
        return PhysicalFile(guidePath, "application/pdf", "payslip-guide.pdf");
    }
}
