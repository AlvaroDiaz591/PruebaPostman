import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class ExternalApiError(Exception):
    def __init__(self, message, status_code=502):
        super().__init__(message)
        self.status_code = status_code


def fetch_json(url, headers=None, timeout=10):
    request = Request(url=url, headers=headers or {}, method="GET")

    try:
        with urlopen(request, timeout=timeout) as response:
            charset = response.headers.get_content_charset() or "utf-8"
            payload = response.read().decode(charset)
            return json.loads(payload)
    except HTTPError as exc:
        details = exc.read().decode("utf-8", errors="replace")
        raise ExternalApiError(
            f"La API externa devolvio {exc.code}: {details}",
            status_code=exc.code,
        ) from exc
    except URLError as exc:
        raise ExternalApiError("No se pudo conectar con la API externa") from exc
    except json.JSONDecodeError as exc:
        raise ExternalApiError("La respuesta de la API externa no es JSON valido") from exc


def get_todo(todo_id):
    return fetch_json(f"https://jsonplaceholder.typicode.com/todos/{todo_id}")


def get_covid_by_country(country_code):
    rapidapi_key = os.getenv("RAPIDAPI_KEY")
    if not rapidapi_key:
        raise ExternalApiError(
            "Falta configurar la variable RAPIDAPI_KEY en el entorno",
            status_code=500,
        )

    query = urlencode({"format": "json", "code": country_code.lower()})
    url = f"https://covid-19-data.p.rapidapi.com/country/code?{query}"

    headers = {
        "Content-Type": "application/json",
        "x-rapidapi-host": "covid-19-data.p.rapidapi.com",
        "x-rapidapi-key": rapidapi_key,
    }

    return fetch_json(url=url, headers=headers)
