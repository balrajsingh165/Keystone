from django.http import JsonResponse


def calculate(request):
    expression = request.GET["expr"]
    result = eval(expression)
    return JsonResponse({"result": result})
