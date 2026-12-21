from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from .calculations import calculate_screening
from .forms import CalculatorInputForm


@require_http_methods(["GET", "POST"])
def calculator(request):
    form = CalculatorInputForm(
        request.POST if request.method == "POST" else None
    )
    result = None

    if request.method == "POST" and form.is_valid():
        result = calculate_screening(form.to_calculation_inputs())

    context = {
        "form": form,
        "result": result,
    }
    if request.headers.get("HX-Request") == "true":
        return render(request, "ro_calculator/_calculator_widget.html", context)
    return render(request, "ro_calculator/calculator.html", context)
