from django import forms
from django.core.validators import MinValueValidator


class ContactRequestForm(forms.Form):
    name = forms.CharField(
        label="Nom",
        max_length=150,
        widget=forms.TextInput(attrs={"autocomplete": "name"}),
    )
    email = forms.EmailField(
        label="Adresse e-mail",
        max_length=254,
        widget=forms.EmailInput(attrs={"autocomplete": "email"}),
    )
    phone = forms.CharField(
        label="Téléphone (facultatif)",
        required=False,
        max_length=40,
        widget=forms.TelInput(attrs={"autocomplete": "tel"}),
    )
    project_type = forms.CharField(
        label="Type de projet",
        max_length=120,
        widget=forms.TextInput(attrs={"autocomplete": "off"}),
    )
    permeate_flow_m3h = forms.DecimalField(
        label="Débit souhaité (m³/h) — facultatif",
        required=False,
        max_digits=12,
        decimal_places=4,
        validators=[MinValueValidator(0.0001)],
        widget=forms.NumberInput(attrs={"min": "0.0001", "step": "any"}),
    )
    message = forms.CharField(
        label="Message",
        max_length=5000,
        widget=forms.Textarea(attrs={"rows": 6}),
    )
    website = forms.CharField(
        label="Ne pas remplir ce champ",
        required=False,
        widget=forms.TextInput(
            attrs={
                "autocomplete": "off",
                "tabindex": "-1",
                "aria-hidden": "true",
            }
        ),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs["class"] = "form-control"
            if name != "website":
                field.widget.attrs["aria-describedby"] = f"id_{name}_errors"

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get("website"):
            self.add_error(None, "La demande n’a pas pu être traitée.")
        for name, field in self.fields.items():
            if self._errors.get(name):
                field.widget.attrs["aria-invalid"] = "true"
            else:
                field.widget.attrs.pop("aria-invalid", None)
        return cleaned_data
