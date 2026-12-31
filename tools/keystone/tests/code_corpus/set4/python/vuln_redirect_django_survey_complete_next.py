from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.views.decorators.http import require_GET

from .models import SurveyResponse


@require_GET
def complete_survey(request, response_id):
    response = get_object_or_404(SurveyResponse, pk=response_id, completed_at__isnull=True)
    response.completed_at = timezone.now()
    response.save(update_fields=["completed_at"])
    request.session["last_survey"] = response.survey_id
    destination = request.GET.get("next", "/surveys/thanks/")
    return redirect(destination)
