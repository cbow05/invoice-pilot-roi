"""Scenario assumptions and year-one economics for an invoice triage pilot."""

from decimal import Decimal, ROUND_HALF_UP

from django import forms


class PilotAssumptionsForm(forms.Form):
    volume = forms.IntegerField(label="Invoices per month", min_value=1, max_value=1_000_000)
    manual_minutes = forms.DecimalField(label="Manual minutes per invoice", min_value=0, max_value=480, decimal_places=1)
    assisted_minutes = forms.DecimalField(label="Assisted minutes per invoice", min_value=0, max_value=480, decimal_places=1)
    escalation_rate = forms.IntegerField(label="Invoices escalated (%)", min_value=0, max_value=100)
    escalation_minutes = forms.DecimalField(label="Extra minutes per escalation", min_value=0, max_value=480, decimal_places=1)
    labor_rate = forms.IntegerField(label="Staff cost per hour ($)", min_value=0, max_value=1_000)
    value_rate = forms.IntegerField(label="Capacity converted to value (%)", min_value=0, max_value=100)
    setup_cost = forms.IntegerField(label="One-time setup cost ($)", min_value=0, max_value=10_000_000)
    annual_cost = forms.IntegerField(label="Annual running cost ($)", min_value=0, max_value=10_000_000)


BASE_ASSUMPTIONS = {
    "volume": 2_000,
    "manual_minutes": 8,
    "assisted_minutes": 3,
    "escalation_rate": 25,
    "escalation_minutes": 8,
    "labor_rate": 45,
    "value_rate": 60,
    "setup_cost": 12_000,
    "annual_cost": 18_000,
}

SCENARIOS = {
    "base": {"label": "Base case", "overrides": {}},
    "more-review": {"label": "More exceptions", "overrides": {"escalation_rate": 50}},
    "more-value": {"label": "More capacity reused", "overrides": {"value_rate": 85}},
}


def estimate_pilot(assumptions):
    """Calculate economics from validated form values or a preset dictionary."""
    # Presets use integers. Convert before dividing so they follow the same
    # decimal arithmetic as the values supplied by the Django form.
    assumptions = {k: Decimal(str(v)) for k, v in assumptions.items()}
    manual = assumptions["manual_minutes"]
    escalation = assumptions["escalation_minutes"] * assumptions["escalation_rate"] / 100
    assisted = assumptions["assisted_minutes"] + escalation
    hours_saved = (manual - assisted) * assumptions["volume"] * 12 / 60
    capacity_value = hours_saved * assumptions["labor_rate"]
    if capacity_value > 0:
        gross_value = capacity_value * assumptions["value_rate"] / 100
    else:
        gross_value = capacity_value

    run_cost = assumptions["annual_cost"]
    setup_cost = assumptions["setup_cost"]
    annual_cost = setup_cost + run_cost
    net_value = (gross_value - annual_cost).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    repeat_value = gross_value - run_cost
    chart_scale = max(manual, assisted, Decimal(1))
    return {
        "net_value": net_value,
        "staff_hours": abs(hours_saved),
        "adds_staff_time": hours_saved < 0,
        "gross_value": gross_value,
        "setup_cost": setup_cost,
        "run_cost": run_cost,
        "payback_months": setup_cost * Decimal(12) / repeat_value if repeat_value > 0 else None,
        "break_even_rate": annual_cost * Decimal(100) / capacity_value if capacity_value > 0 else None,
        "manual_minutes": manual,
        "assisted_minutes": assisted,
        "manual_width": round(manual / chart_scale * 100),
        "assisted_width": round(assisted / chart_scale * 100),
    }


def pilot_context(query):
    scenario = query.get("scenario", "base")
    if any(field in query for field in PilotAssumptionsForm.base_fields):
        scenario = ""
        data = query
    else:
        if scenario not in SCENARIOS:
            scenario = "base"
        data = {**BASE_ASSUMPTIONS, **SCENARIOS[scenario]["overrides"]}

    form = PilotAssumptionsForm(data, label_suffix="")
    return {
        "form": form,
        "estimate": estimate_pilot(form.cleaned_data) if form.is_valid() else None,
        "scenario": scenario,
        "scenarios": SCENARIOS,
    }
