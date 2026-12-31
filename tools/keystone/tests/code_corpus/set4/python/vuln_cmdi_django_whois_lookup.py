import subprocess

from django.http import HttpResponseBadRequest, JsonResponse
from django.views.decorators.http import require_GET


@require_GET
def domain_whois(request):
    domain = request.GET.get("domain", "").strip()
    if not domain:
        return HttpResponseBadRequest("domain is required")
    registrar_only = request.GET.get("brief") == "1"
    cmd = "whois " + domain
    if registrar_only:
        cmd += " | grep -i registrar"
    proc = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=20)
    return JsonResponse({"domain": domain, "raw": proc.stdout, "exit": proc.returncode})
