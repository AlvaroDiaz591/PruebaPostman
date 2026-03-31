from django.urls import path

from .views import covid_proxy, health_check, todo_proxy

urlpatterns = [
    path("health/", health_check, name="health-check"),
    path("todo/", todo_proxy, name="todo-proxy"),
    path("covid/", covid_proxy, name="covid-proxy"),
]
