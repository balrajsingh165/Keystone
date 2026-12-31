from django.http import HttpResponse
from django.views import View

from .models import Article


class SearchView(View):
    def get(self, request):
        term = request.GET.get("q", "")
        matches = Article.objects.filter(title__icontains=term)[:20]
        items = "".join("<li>Article #%d</li>" % a.pk for a in matches)
        page = (
            "<html><body><h2>Results for " + term + "</h2>"
            "<ul>" + items + "</ul></body></html>"
        )
        return HttpResponse(page)
