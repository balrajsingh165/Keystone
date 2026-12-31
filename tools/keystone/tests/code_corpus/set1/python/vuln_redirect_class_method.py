from django.http import HttpResponseRedirect
from django.views import View


class LoginDone(View):
    def get(self, request):
        return self._go(request.GET.get("next"))

    def _go(self, target):
        return HttpResponseRedirect(target)
