from django.http import JsonResponse
from django.views.decorators.http import require_GET

from .services import ExternalApiError, get_covid_by_country, get_todo


@require_GET
def health_check(request):
    return JsonResponse(
        {
            "estado": "ok",
            "mensaje": "API Django lista",
            "rutas": [
                "/api/health/",
                "/api/todo/?id=1",
                "/api/covid/?code=it",
            ],
        }
    )


@require_GET
def todo_proxy(request):
    todo_id = request.GET.get("id", "1")

    if not todo_id.isdigit() or int(todo_id) <= 0:
        return JsonResponse({"error": "El parametro id debe ser un entero positivo"}, status=400)

    try:
        todo = get_todo(todo_id)
        return JsonResponse({"origen": "jsonplaceholder", "datos": todo})
    except ExternalApiError as exc:
        return JsonResponse({"error": str(exc)}, status=exc.status_code)


@require_GET
def covid_proxy(request):
    country_code = request.GET.get("code", "it").strip().lower()

    if len(country_code) != 2 or not country_code.isalpha():
        return JsonResponse(
            {"error": "El parametro code debe ser un codigo ISO de 2 letras, por ejemplo it"},
            status=400,
        )

    try:
        response = get_covid_by_country(country_code)
        return JsonResponse({"origen": "rapidapi-covid", "datos": response})
    except ExternalApiError as exc:
        return JsonResponse({"error": str(exc)}, status=exc.status_code)
