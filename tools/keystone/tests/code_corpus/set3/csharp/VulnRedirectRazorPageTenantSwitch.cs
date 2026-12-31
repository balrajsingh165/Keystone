using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.RazorPages;

namespace Portal.Pages.Tenants;

public class SwitchModel : PageModel
{
    private readonly ITenantMembership _membership;

    public SwitchModel(ITenantMembership membership) => _membership = membership;

    [BindProperty(SupportsGet = true)]
    public string? ReturnUrl { get; set; }

    [BindProperty(SupportsGet = true)]
    public Guid TenantId { get; set; }

    public async Task<IActionResult> OnGetAsync()
    {
        if (!await _membership.IsMemberAsync(User, TenantId))
        {
            return Forbid();
        }

        Response.Cookies.Append("active_tenant", TenantId.ToString(), new CookieOptions { HttpOnly = true, Secure = true });
        return Redirect(string.IsNullOrWhiteSpace(ReturnUrl) ? "/dashboard" : ReturnUrl);
    }
}
