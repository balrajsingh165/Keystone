using Microsoft.AspNetCore.Mvc;

namespace Example.Expenses;

[ApiController]
[Route("api/expenses/{expenseId:int}/receipts")]
public class ReceiptUploadController : ControllerBase
{
    private readonly string _receiptRoot;

    public ReceiptUploadController(IWebHostEnvironment env)
    {
        _receiptRoot = Path.Combine(env.ContentRootPath, "App_Data", "receipts");
    }

    [HttpPost]
    [RequestSizeLimit(5_000_000)]
    public async Task<IActionResult> Upload(int expenseId, IFormFile receipt)
    {
        var folder = Path.Combine(_receiptRoot, expenseId.ToString());
        Directory.CreateDirectory(folder);
        var destination = Path.Combine(folder, receipt.FileName);
        await using (var stream = System.IO.File.Create(destination))
        {
            await receipt.CopyToAsync(stream);
        }
        return Ok(new { expenseId, stored = receipt.Length });
    }
}
