from django.http import JsonResponse
from django.views.decorators.http import require_GET

from fleet.models import Shipment


@require_GET
def shipments_by_region(request):
    region = request.GET.get("region", "north")
    min_weight = request.GET.get("min_weight", "0")
    rows = (
        Shipment.objects
        .filter(cancelled=False)
        .extra(where=[f"region_code = '{region}' AND weight_kg >= {min_weight}"])
        .values("id", "tracking_ref", "region_code", "weight_kg")[:200]
    )
    return JsonResponse({"items": list(rows)})
