from dataclasses import dataclass
from decimal import Decimal, ROUND_CEILING


@dataclass(frozen=True, slots=True)
class ROCalculationInputs:
    permeate_flow_m3h: Decimal
    recovery_fraction: Decimal
    design_flux_lmh: Decimal
    element_area_m2: Decimal
    pump_pressure_rise_bar: Decimal
    pump_efficiency_fraction: Decimal
    motor_efficiency_fraction: Decimal
    vfd_efficiency_fraction: Decimal
    feed_tds_mg_l: Decimal | None = None
    permeate_tds_mg_l: Decimal | None = None


@dataclass(frozen=True, slots=True)
class ROCalculationResult:
    permeate_flow_m3h: Decimal
    recovery_fraction: Decimal
    recovery_percent: Decimal
    feed_flow_m3h: Decimal
    concentrate_flow_m3h: Decimal
    element_count: int
    total_membrane_area_m2: Decimal
    average_flux_lmh: Decimal
    pump_shaft_power_kw: Decimal
    pump_electrical_power_kw: Decimal
    specific_energy_kwh_m3: Decimal
    concentrate_tds_mg_l: Decimal | None
    feed_salt_mass_kg_h: Decimal | None
    permeate_salt_mass_kg_h: Decimal | None
    concentrate_salt_mass_kg_h: Decimal | None


def _require_decimal(name: str, value: Decimal) -> None:
    if not isinstance(value, Decimal):
        raise TypeError(f"{name} must be a Decimal.")
    if not value.is_finite():
        raise ValueError(f"{name} must be finite.")


def _require_positive(name: str, value: Decimal) -> None:
    _require_decimal(name, value)
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero.")


def calculate_screening(inputs: ROCalculationInputs) -> ROCalculationResult:
    _require_positive("permeate_flow_m3h", inputs.permeate_flow_m3h)
    _require_positive("design_flux_lmh", inputs.design_flux_lmh)
    _require_positive("element_area_m2", inputs.element_area_m2)
    _require_positive("pump_pressure_rise_bar", inputs.pump_pressure_rise_bar)

    _require_decimal("recovery_fraction", inputs.recovery_fraction)
    if not Decimal("0") < inputs.recovery_fraction < Decimal("1"):
        raise ValueError("recovery_fraction must be strictly between zero and one.")

    for name, efficiency in (
        ("pump_efficiency_fraction", inputs.pump_efficiency_fraction),
        ("motor_efficiency_fraction", inputs.motor_efficiency_fraction),
        ("vfd_efficiency_fraction", inputs.vfd_efficiency_fraction),
    ):
        _require_decimal(name, efficiency)
        if not Decimal("0") < efficiency <= Decimal("1"):
            raise ValueError(f"{name} must be greater than zero and at most one.")

    has_feed_tds = inputs.feed_tds_mg_l is not None
    has_permeate_tds = inputs.permeate_tds_mg_l is not None
    if has_feed_tds != has_permeate_tds:
        raise ValueError("Both feed and permeate TDS are required for a salt balance.")
    if has_feed_tds:
        feed_tds_mg_l = inputs.feed_tds_mg_l
        permeate_tds_mg_l = inputs.permeate_tds_mg_l
        if feed_tds_mg_l is None or permeate_tds_mg_l is None:
            raise ValueError("Both feed and permeate TDS are required for a salt balance.")
        _require_positive("feed_tds_mg_l", feed_tds_mg_l)
        _require_decimal("permeate_tds_mg_l", permeate_tds_mg_l)
        if permeate_tds_mg_l < 0:
            raise ValueError("permeate_tds_mg_l cannot be negative.")
        if permeate_tds_mg_l > feed_tds_mg_l:
            raise ValueError("permeate_tds_mg_l cannot exceed feed_tds_mg_l.")

    feed_flow_m3h = inputs.permeate_flow_m3h / inputs.recovery_fraction
    concentrate_flow_m3h = feed_flow_m3h - inputs.permeate_flow_m3h
    required_area_m2 = (
        inputs.permeate_flow_m3h * Decimal("1000") / inputs.design_flux_lmh
    )
    required_element_count = required_area_m2 / inputs.element_area_m2
    element_count = int(
        required_element_count.to_integral_value(rounding=ROUND_CEILING)
    )
    total_membrane_area_m2 = Decimal(element_count) * inputs.element_area_m2
    average_flux_lmh = (
        inputs.permeate_flow_m3h * Decimal("1000") / total_membrane_area_m2
    )

    pump_shaft_power_kw = (
        feed_flow_m3h
        * inputs.pump_pressure_rise_bar
        / (Decimal("36") * inputs.pump_efficiency_fraction)
    )
    pump_electrical_power_kw = pump_shaft_power_kw / (
        inputs.motor_efficiency_fraction * inputs.vfd_efficiency_fraction
    )
    specific_energy_kwh_m3 = (
        pump_electrical_power_kw / inputs.permeate_flow_m3h
    )

    concentrate_tds_mg_l = None
    feed_salt_mass_kg_h = None
    permeate_salt_mass_kg_h = None
    concentrate_salt_mass_kg_h = None
    if has_feed_tds and inputs.feed_tds_mg_l is not None:
        permeate_tds_mg_l = inputs.permeate_tds_mg_l
        if permeate_tds_mg_l is None:
            raise ValueError("Both feed and permeate TDS are required for a salt balance.")
        feed_salt_mass_kg_h = (
            feed_flow_m3h * inputs.feed_tds_mg_l / Decimal("1000")
        )
        permeate_salt_mass_kg_h = (
            inputs.permeate_flow_m3h * permeate_tds_mg_l / Decimal("1000")
        )
        concentrate_salt_mass_kg_h = (
            feed_salt_mass_kg_h - permeate_salt_mass_kg_h
        )
        concentrate_tds_mg_l = (
            concentrate_salt_mass_kg_h
            * Decimal("1000")
            / concentrate_flow_m3h
        )

    return ROCalculationResult(
        permeate_flow_m3h=inputs.permeate_flow_m3h,
        recovery_fraction=inputs.recovery_fraction,
        recovery_percent=inputs.recovery_fraction * Decimal("100"),
        feed_flow_m3h=feed_flow_m3h,
        concentrate_flow_m3h=concentrate_flow_m3h,
        element_count=element_count,
        total_membrane_area_m2=total_membrane_area_m2,
        average_flux_lmh=average_flux_lmh,
        pump_shaft_power_kw=pump_shaft_power_kw,
        pump_electrical_power_kw=pump_electrical_power_kw,
        specific_energy_kwh_m3=specific_energy_kwh_m3,
        concentrate_tds_mg_l=concentrate_tds_mg_l,
        feed_salt_mass_kg_h=feed_salt_mass_kg_h,
        permeate_salt_mass_kg_h=permeate_salt_mass_kg_h,
        concentrate_salt_mass_kg_h=concentrate_salt_mass_kg_h,
    )
