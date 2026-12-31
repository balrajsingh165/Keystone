from django.http import JsonResponse
from django.views.decorators.http import require_GET

from fleet.models import Shipment


@require_GET
def shipments_by_carrier(request):
    carrier = request.GET.get("carrier", "")
    try:
        min_weight = float(request.GET.get("min_weight", "0"))
    except ValueError:
        return JsonResponse({"error": "min_weight must be a number"}, status=400)
    rows = (
        Shipment.objects
        .filter(cancelled=False)
        .extra(where=["carrier_code = %s AND weight_kg >= %s"], params=[carrier, min_weight])
        .values("id", "tracking_ref", "carrier_code", "weight_kg")[:200]
    )
    return JsonResponse({"items": list(rows)})
