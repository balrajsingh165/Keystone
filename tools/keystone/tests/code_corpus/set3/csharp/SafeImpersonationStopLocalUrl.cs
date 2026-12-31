using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.RazorPages;

namespace Portal.Pages.Support;

public class StopImpersonationModel : PageModel
{
    private readonly IImpersonationService _impersonation;

    public StopImpersonationModel(IImpersonationService impersonation) => _impersonation = impersonation;

    [BindProperty(SupportsGet = true)]
    public string? ReturnUrl { get; set; }

    public async Task<IActionResult> OnPostAsync()
    {
        await _impersonation.StopAsync(User);
        Response.Cookies.Delete("impersonated_user");

        if (!string.IsNullOrEmpty(ReturnUrl) && Url.IsLocalUrl(ReturnUrl))
        {
            return Redirect(ReturnUrl);
        }
        return RedirectToPage("/Support/Index");
    }
}
