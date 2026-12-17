"""Business tool: calculate_repair_estimate (self-contained)."""

from typing import Any

from langchain_core.tools import tool

from knowledgehub.schemas.tools import CalculateRepairEstimateInput

LABOR_RATES = {"body": 95.0, "paint": 85.0, "mechanical": 120.0, "glass": 75.0}


def calculate_repair_estimate_fn(
    labor_hours: float,
    labor_type: str = "body",
    parts_cost: float = 0.0,
    deductible: float = 500.0,
    include_adas: bool = False,
    vehicle_acv: float | None = None,
) -> dict[str, Any]:
    v = CalculateRepairEstimateInput(
        labor_hours=labor_hours, labor_type=labor_type, parts_cost=parts_cost, deductible=deductible, include_adas=include_adas  # type: ignore[arg-type]
    )
    labor_cost = round(v.labor_hours * LABOR_RATES.get(v.labor_type, 95.0), 2)
    paint_cost = round(v.labor_hours * 38.0, 2) if v.labor_type in ("body", "paint") else 0.0
    adas_fee = 350.0 if v.include_adas else 0.0
    gross = round(labor_cost + paint_cost + v.parts_cost + adas_fee, 2)
    return {
        "labor_cost": labor_cost,
        "paint_materials_cost": paint_cost,
        "parts_cost": round(v.parts_cost, 2),
        "adas_calibration_fee": adas_fee,
        "gross_estimate": gross,
        "deductible_applied": round(v.deductible, 2),
        "net_payout": round(max(0.0, gross - v.deductible), 2),
    }


@tool("calculate_repair_estimate", args_schema=CalculateRepairEstimateInput)
def calculate_repair_estimate(
    labor_hours: float,
    labor_type: str = "body",
    parts_cost: float = 0.0,
    deductible: float = 500.0,
    include_adas: bool = False,
    vehicle_acv: float | None = None,
) -> dict[str, Any]:
    """Calculate deterministic repair estimate and net payout."""
    return calculate_repair_estimate_fn(labor_hours, labor_type, parts_cost, deductible, include_adas, vehicle_acv)
