import pickle

from django.http import HttpResponseBadRequest, JsonResponse
from django.views import View

from forecasting.registry import ModelRegistry


class SnapshotUploadView(View):
    registry = ModelRegistry()

    def post(self, request, model_name):
        upload = request.FILES.get("snapshot")
        if upload is None:
            return HttpResponseBadRequest("snapshot file is required")
        if upload.size > 20 * 1024 * 1024:
            return HttpResponseBadRequest("snapshot too large")
        estimator = pickle.loads(upload.read())
        version = self.registry.register(model_name, estimator)
        return JsonResponse({"model": model_name, "version": version}, status=201)
