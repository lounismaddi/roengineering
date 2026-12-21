from django.urls import path

from . import views

app_name = "ro_calculator"

urlpatterns = [
    path("", views.calculator, name="calculator"),
]
