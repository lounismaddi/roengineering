from decimal import Decimal

from django import forms

from .calculations import ROCalculationInputs


class CalculatorInputForm(forms.Form):
    permeate_flow_m3h = forms.DecimalField(
        label="Débit de perméat (m³/h)",
        max_digits=12,
        decimal_places=4,
        help_text="Débit de production visé.",
        widget=forms.NumberInput(attrs={"min": "0", "step": "any"}),
    )
    recovery_percent = forms.DecimalField(
        label="Conversion / récupération (%)",
        max_digits=7,
        decimal_places=4,
        help_text="Rapport débit perméat / débit d’alimentation; strictement entre 0 et 100 %.",
        widget=forms.NumberInput(attrs={"min": "0", "max": "100", "step": "any"}),
    )
    design_flux_lmh = forms.DecimalField(
        label="Flux moyen visé (LMH)",
        max_digits=12,
        decimal_places=4,
        help_text="À choisir selon la source et les limites du fabricant.",
        widget=forms.NumberInput(attrs={"min": "0", "step": "any"}),
    )
    element_area_m2 = forms.DecimalField(
        label="Surface active par élément (m²)",
        max_digits=12,
        decimal_places=4,
        help_text="Valeur de l’élément membranaire sélectionné.",
        widget=forms.NumberInput(attrs={"min": "0", "step": "any"}),
    )
    pump_pressure_rise_bar = forms.DecimalField(
        label="Différence de pression fournie par la pompe (bar)",
        max_digits=12,
        decimal_places=4,
        help_text="Différence de pression à travers la pompe, pas une pression de service isolée.",
        widget=forms.NumberInput(attrs={"min": "0", "step": "any"}),
    )
    pump_efficiency_percent = forms.DecimalField(
        label="Rendement de la pompe (%)",
        max_digits=7,
        decimal_places=4,
        help_text="Rendement hydraulique utilisé pour estimer la puissance à l’arbre.",
        widget=forms.NumberInput(attrs={"min": "0", "max": "100", "step": "any"}),
    )
    motor_efficiency_percent = forms.DecimalField(
        label="Rendement du moteur (%)",
        max_digits=7,
        decimal_places=4,
        help_text="Utilisé pour convertir la puissance à l’arbre en puissance électrique.",
        widget=forms.NumberInput(attrs={"min": "0", "max": "100", "step": "any"}),
    )
    vfd_efficiency_percent = forms.DecimalField(
        label="Rendement du variateur (%)",
        max_digits=7,
        decimal_places=4,
        help_text="Utilisé pour estimer la puissance électrique absorbée.",
        widget=forms.NumberInput(attrs={"min": "0", "max": "100", "step": "any"}),
    )
    feed_tds_mg_l = forms.DecimalField(
        label="TDS de l’eau d’alimentation (mg/L) — facultatif",
        required=False,
        max_digits=12,
        decimal_places=4,
        help_text="Renseignez aussi le TDS du perméat pour activer le bilan de sel simplifié.",
        widget=forms.NumberInput(attrs={"min": "0", "step": "any"}),
    )
    permeate_tds_mg_l = forms.DecimalField(
        label="TDS du perméat (mg/L) — facultatif",
        required=False,
        max_digits=12,
        decimal_places=4,
        help_text="À renseigner avec le TDS d’alimentation; utilisez une spécification ou une mesure.",
        widget=forms.NumberInput(attrs={"min": "0", "step": "any"}),
    )

    positive_fields = (
        "permeate_flow_m3h",
        "design_flux_lmh",
        "element_area_m2",
        "pump_pressure_rise_bar",
        "pump_efficiency_percent",
        "motor_efficiency_percent",
        "vfd_efficiency_percent",
    )
    efficiency_fields = (
        "pump_efficiency_percent",
        "motor_efficiency_percent",
        "vfd_efficiency_percent",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs["class"] = "form-control"
            field.widget.attrs["inputmode"] = "decimal"
            field.widget.attrs["aria-describedby"] = (
                f"id_{name}_help id_{name}_errors"
            )

    def clean(self):
        cleaned_data = super().clean()

        for name in self.positive_fields:
            value = cleaned_data.get(name)
            if value is not None and (not value.is_finite() or value <= 0):
                self.add_error(name, "Saisissez une valeur strictement positive.")

        recovery_percent = cleaned_data.get("recovery_percent")
        if recovery_percent is not None and (
            not recovery_percent.is_finite()
            or not Decimal("0") < recovery_percent < Decimal("100")
        ):
            self.add_error(
                "recovery_percent",
                "La conversion doit être strictement comprise entre 0 et 100 %.",
            )

        for name in self.efficiency_fields:
            value = cleaned_data.get(name)
            if value is not None and (
                not value.is_finite() or value > Decimal("100")
            ):
                self.add_error(name, "Le rendement doit être supérieur à 0 et au plus égal à 100 %.")

        feed_tds_mg_l = cleaned_data.get("feed_tds_mg_l")
        permeate_tds_mg_l = cleaned_data.get("permeate_tds_mg_l")
        if (feed_tds_mg_l is None) != (permeate_tds_mg_l is None):
            message = "Renseignez les deux valeurs de TDS ou laissez les deux champs vides."
            self.add_error("feed_tds_mg_l", message)
            self.add_error("permeate_tds_mg_l", message)
        elif feed_tds_mg_l is not None and permeate_tds_mg_l is not None:
            if not feed_tds_mg_l.is_finite() or feed_tds_mg_l <= 0:
                self.add_error("feed_tds_mg_l", "Le TDS d’alimentation doit être positif.")
            if not permeate_tds_mg_l.is_finite() or permeate_tds_mg_l < 0:
                self.add_error("permeate_tds_mg_l", "Le TDS du perméat ne peut pas être négatif.")
            elif permeate_tds_mg_l > feed_tds_mg_l:
                self.add_error(
                    "permeate_tds_mg_l",
                    "Pour ce bilan simplifié, le TDS du perméat ne doit pas dépasser celui de l’alimentation.",
                )

        for name, field in self.fields.items():
            if self._errors.get(name):
                field.widget.attrs["aria-invalid"] = "true"
            else:
                field.widget.attrs.pop("aria-invalid", None)

        return cleaned_data

    def to_calculation_inputs(self) -> ROCalculationInputs:
        if not self.is_valid():
            raise ValueError("Les données du formulaire doivent être valides.")

        data = self.cleaned_data
        return ROCalculationInputs(
            permeate_flow_m3h=data["permeate_flow_m3h"],
            recovery_fraction=data["recovery_percent"] / Decimal("100"),
            design_flux_lmh=data["design_flux_lmh"],
            element_area_m2=data["element_area_m2"],
            pump_pressure_rise_bar=data["pump_pressure_rise_bar"],
            pump_efficiency_fraction=(
                data["pump_efficiency_percent"] / Decimal("100")
            ),
            motor_efficiency_fraction=(
                data["motor_efficiency_percent"] / Decimal("100")
            ),
            vfd_efficiency_fraction=(
                data["vfd_efficiency_percent"] / Decimal("100")
            ),
            feed_tds_mg_l=data.get("feed_tds_mg_l"),
            permeate_tds_mg_l=data.get("permeate_tds_mg_l"),
        )
