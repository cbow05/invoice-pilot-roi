from django.shortcuts import render
from django.urls import path

from .calculator import pilot_context


def index(request):
    return render(request, "finance_pilot/index.html", {"pilot": pilot_context(request.GET)})


urlpatterns = [path("", index, name="calculator")]
