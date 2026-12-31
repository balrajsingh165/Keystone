import subprocess

from django.http import JsonResponse
from django.views.decorators.http import require_POST

MEDIA_ROOT = "/srv/media"


@require_POST
def make_thumbnail(request):
    opts = {
        "source": request.POST.get("source", ""),
        "width": request.POST.get("width", "200"),
    }
    cmd = "convert {root}/{source} -resize {width}x {root}/thumbs/latest.png".format(
        root=MEDIA_ROOT, **opts
    )
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return JsonResponse({"ok": result.returncode == 0, "log": result.stderr})
