"""Illustrative hematite reduction and electricity accounting, per batch."""

from dataclasses import dataclass
import argparse
import csv
import math
import sys


# Consistent rounded molar masses, kg/kmol.
FE = 55.845
O = 15.999
H = 1.008
FE2O3 = 2 * FE + 3 * O
H2 = 2 * H
H2O = 2 * H + O


@dataclass(frozen=True)
class Inputs:
    ore_kg: float = 1000.0
    hematite_fraction: float = 0.95
    conversion: float = 0.90
    hydrogen_utilization: float = 0.70
    electrolysis_kwh_per_kg_h2: float = 50.0
    heat_kwh_per_kg_ore: float = 0.60
    heater_efficiency: float = 0.90

    def __post_init__(self):
        for name, value in vars(self).items():
            if not math.isfinite(value):
                raise ValueError(f"{name} must be finite")
        for name in ("ore_kg", "electrolysis_kwh_per_kg_h2", "heat_kwh_per_kg_ore"):
            if getattr(self, name) < 0:
                raise ValueError(f"{name} must be nonnegative")
        for name in ("hematite_fraction", "conversion"):
            if not 0 <= getattr(self, name) <= 1:
                raise ValueError(f"{name} must be between 0 and 1")
        for name in ("hydrogen_utilization", "heater_efficiency"):
            if not 0 < getattr(self, name) <= 1:
                raise ValueError(f"{name} must be greater than 0 and at most 1")


@dataclass(frozen=True)
class Results:
    iron_kg: float
    unreacted_hematite_kg: float
    gangue_kg: float
    hydrogen_reacted_kg: float
    hydrogen_feed_kg: float
    hydrogen_out_kg: float
    water_product_kg: float
    electrolysis_electricity_kwh: float
    delivered_heat_kwh: float
    heater_electricity_kwh: float
    total_electricity_kwh: float
    hydrogen_feed_lhv_kwh: float


def calculate(inputs: Inputs) -> Results:
    """Calculate mass flows and electricity requirements without recycle."""
    hematite = inputs.ore_kg * inputs.hematite_fraction
    reacted_kmol = hematite * inputs.conversion / FE2O3
    hydrogen_reacted = 3 * reacted_kmol * H2
    hydrogen_feed = hydrogen_reacted / inputs.hydrogen_utilization
    delivered_heat = inputs.ore_kg * inputs.heat_kwh_per_kg_ore
    electrolysis_electricity = hydrogen_feed * inputs.electrolysis_kwh_per_kg_h2
    heater_electricity = delivered_heat / inputs.heater_efficiency
    result = Results(
        iron_kg=2 * reacted_kmol * FE,
        unreacted_hematite_kg=hematite * (1 - inputs.conversion),
        gangue_kg=inputs.ore_kg - hematite,
        hydrogen_reacted_kg=hydrogen_reacted,
        hydrogen_feed_kg=hydrogen_feed,
        hydrogen_out_kg=hydrogen_feed - hydrogen_reacted,
        water_product_kg=3 * reacted_kmol * H2O,
        electrolysis_electricity_kwh=electrolysis_electricity,
        delivered_heat_kwh=delivered_heat,
        heater_electricity_kwh=heater_electricity,
        total_electricity_kwh=electrolysis_electricity + heater_electricity,
        hydrogen_feed_lhv_kwh=hydrogen_feed * 33.33,
    )
    if not all(math.isfinite(value) for value in vars(result).values()):
        raise ValueError("calculation exceeds the finite numerical range")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ore-kg", type=float, default=1000.0)
    parser.add_argument("--hematite-fraction", type=float, default=0.95)
    parser.add_argument("--conversion", type=float, default=0.90)
    parser.add_argument("--hydrogen-utilization", type=float, default=0.70)
    parser.add_argument("--electrolysis-kwh-per-kg-h2", type=float, default=50.0)
    parser.add_argument("--heat-kwh-per-kg-ore", type=float, default=0.60)
    parser.add_argument("--heater-efficiency", type=float, default=0.90)
    parser.add_argument(
        "--scenarios", action="store_true",
        help="compare H2 utilization of 0.50, 0.70 and 0.90 as CSV",
    )
    args = vars(parser.parse_args())
    scenarios = args.pop("scenarios")
    try:
        inputs = Inputs(**args)
        if scenarios:
            results = [
                (utilization, calculate(Inputs(
                    **(vars(inputs) | {"hydrogen_utilization": utilization})
                )))
                for utilization in (0.50, 0.70, 0.90)
            ]
            writer = csv.writer(sys.stdout)
            writer.writerow(("hydrogen_utilization", *Results.__dataclass_fields__))
            for utilization, result in results:
                writer.writerow((utilization, *vars(result).values()))
        else:
            result = calculate(inputs)
            for name, value in vars(result).items():
                print(f"{name}: {value:.3f}")
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
