using Microsoft.AspNetCore.Mvc;
using Microsoft.CodeAnalysis.CSharp.Scripting;
using Microsoft.CodeAnalysis.Scripting;

namespace Sales.Compensation.Api;

public class FormulaInputs
{
    public decimal Revenue { get; set; }
    public decimal Quota { get; set; }
    public int DealsClosed { get; set; }
}

public record FormulaPreview(string Formula, FormulaInputs Inputs);

[ApiController]
[Route("api/commission")]
public class CommissionPreviewController : ControllerBase
{
    private static readonly ScriptOptions Options = ScriptOptions.Default.WithImports("System", "System.Math");

    [HttpPost("preview")]
    public async Task<IActionResult> Preview([FromBody] FormulaPreview preview)
    {
        try
        {
            var payout = await CSharpScript.EvaluateAsync<decimal>(preview.Formula, Options, globals: preview.Inputs);
            return Ok(new { payout = Math.Round(payout, 2) });
        }
        catch (CompilationErrorException ex)
        {
            return BadRequest(new { error = ex.Diagnostics.FirstOrDefault()?.GetMessage() });
        }
    }
}
