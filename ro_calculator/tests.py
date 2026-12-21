from decimal import Decimal

from django.test import Client, SimpleTestCase
from django.urls import reverse

from .calculations import ROCalculationInputs, calculate_screening


def sample_inputs(**overrides) -> ROCalculationInputs:
    values = {
        "permeate_flow_m3h": Decimal("50"),
        "recovery_fraction": Decimal("0.75"),
        "design_flux_lmh": Decimal("30"),
        "element_area_m2": Decimal("37"),
        "pump_pressure_rise_bar": Decimal("12"),
        "pump_efficiency_fraction": Decimal("0.8"),
        "motor_efficiency_fraction": Decimal("0.95"),
        "vfd_efficiency_fraction": Decimal("0.97"),
    }
    values.update(overrides)
    return ROCalculationInputs(**values)


class CalculationTests(SimpleTestCase):
    def test_water_balance_and_element_rounding(self):
        result = calculate_screening(sample_inputs())

        self.assertAlmostEqual(
            float(result.feed_flow_m3h), float(result.permeate_flow_m3h + result.concentrate_flow_m3h)
        )
        self.assertAlmostEqual(float(result.feed_flow_m3h), 66.6666666667)
        self.assertAlmostEqual(float(result.concentrate_flow_m3h), 16.6666666667)
        self.assertEqual(result.element_count, 46)
        self.assertAlmostEqual(
            float(result.average_flux_lmh),
            float(
                result.permeate_flow_m3h
                * Decimal("1000")
                / (Decimal(result.element_count) * Decimal("37"))
            ),
        )

    def test_pump_power_and_specific_energy(self):
        result = calculate_screening(sample_inputs())
        expected_shaft_kw = (
            result.feed_flow_m3h
            * Decimal("12")
            / (Decimal("36") * Decimal("0.8"))
        )
        expected_electrical_kw = expected_shaft_kw / (
            Decimal("0.95") * Decimal("0.97")
        )

        self.assertEqual(result.pump_shaft_power_kw, expected_shaft_kw)
        self.assertEqual(result.pump_electrical_power_kw, expected_electrical_kw)
        self.assertEqual(
            result.specific_energy_kwh_m3,
            expected_electrical_kw / Decimal("50"),
        )

    def test_optional_tds_values_close_the_salt_mass_balance(self):
        result = calculate_screening(
            sample_inputs(
                feed_tds_mg_l=Decimal("3000"),
                permeate_tds_mg_l=Decimal("100"),
            )
        )

        assert result.concentrate_tds_mg_l is not None
        assert result.feed_salt_mass_kg_h is not None
        assert result.permeate_salt_mass_kg_h is not None
        assert result.concentrate_salt_mass_kg_h is not None
        self.assertAlmostEqual(float(result.concentrate_tds_mg_l), 11700.0)
        self.assertAlmostEqual(float(result.feed_salt_mass_kg_h), 200.0)
        self.assertAlmostEqual(float(result.permeate_salt_mass_kg_h), 5.0)
        self.assertAlmostEqual(float(result.concentrate_salt_mass_kg_h), 195.0)
        self.assertAlmostEqual(
            float(result.feed_salt_mass_kg_h),
            float(result.permeate_salt_mass_kg_h + result.concentrate_salt_mass_kg_h),
        )

    def test_salt_balance_is_omitted_when_tds_is_not_supplied(self):
        result = calculate_screening(sample_inputs())

        self.assertIsNone(result.concentrate_tds_mg_l)
        self.assertIsNone(result.feed_salt_mass_kg_h)

    def test_invalid_recovery_and_nonpositive_flow_are_rejected(self):
        for recovery in (Decimal("0"), Decimal("1"), Decimal("1.1")):
            with self.subTest(recovery=recovery), self.assertRaises(ValueError):
                calculate_screening(
                    sample_inputs(recovery_fraction=recovery)
                )

        with self.assertRaises(ValueError):
            calculate_screening(
                sample_inputs(permeate_flow_m3h=Decimal("-1"))
            )

    def test_nonpositive_pump_pressure_is_rejected(self):
        with self.assertRaises(ValueError):
            calculate_screening(
                sample_inputs(pump_pressure_rise_bar=Decimal("0"))
            )


FORM_DATA = {
    "permeate_flow_m3h": "50",
    "recovery_percent": "75",
    "design_flux_lmh": "30",
    "element_area_m2": "37",
    "pump_pressure_rise_bar": "12",
    "pump_efficiency_percent": "80",
    "motor_efficiency_percent": "95",
    "vfd_efficiency_percent": "97",
    "feed_tds_mg_l": "3000",
    "permeate_tds_mg_l": "100",
}


class CalculatorViewTests(SimpleTestCase):
    def test_get_displays_blank_inputs_and_an_initial_instruction(self):
        response = self.client.get(reverse("ro_calculator:calculator"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Renseignez les champs requis")
        self.assertContains(response, 'name="permeate_flow_m3h"')
        self.assertNotContains(response, 'value="50"')

    def test_valid_post_renders_calculation_and_preserves_input(self):
        response = self.client.post(
            reverse("ro_calculator:calculator"),
            FORM_DATA,
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Débit de concentrat")
        self.assertContains(response, "Puissance électrique")
        self.assertContains(response, "11700,0 mg/L")
        self.assertContains(response, 'value="50"')

    def test_htmx_post_returns_only_the_calculator_widget(self):
        response = self.client.post(
            reverse("ro_calculator:calculator"),
            FORM_DATA,
            HTTP_HX_REQUEST="true",
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "<!doctype html", html=False)
        self.assertContains(response, "Résultats de présélection")

    def test_invalid_recovery_shows_inline_error_and_keeps_value(self):
        data = {**FORM_DATA, "recovery_percent": "100"}
        response = self.client.post(
            reverse("ro_calculator:calculator"),
            data,
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "strictement comprise entre 0 et 100 %")
        self.assertContains(response, 'value="100"')
        self.assertNotContains(response, "Résultats de présélection")

    def test_salt_balance_requires_both_optional_tds_values(self):
        data = {**FORM_DATA, "permeate_tds_mg_l": ""}
        response = self.client.post(
            reverse("ro_calculator:calculator"),
            data,
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Renseignez les deux valeurs de TDS")
        self.assertNotContains(response, "Résultats de présélection")

    def test_post_requires_csrf_token(self):
        client = Client(enforce_csrf_checks=True)
        response = client.post(
            reverse("ro_calculator:calculator"),
            FORM_DATA,
        )

        self.assertEqual(response.status_code, 403)
