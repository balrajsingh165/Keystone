import subprocess

from django.http import JsonResponse
from django.views.decorators.http import require_GET

DISK_COMMAND = "df -h /srv/media | tail -n 1"


@require_GET
def disk_usage(request):
    label = request.GET.get("label", "media")
    unit = request.GET.get("unit", "human")
    result = subprocess.run(DISK_COMMAND, shell=True, capture_output=True, text=True)
    fields = result.stdout.split()
    return JsonResponse({
        "label": label[:40],
        "unit": unit,
        "used": fields[2] if len(fields) > 2 else None,
        "available": fields[3] if len(fields) > 3 else None,
    })
