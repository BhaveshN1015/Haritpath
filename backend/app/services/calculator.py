import json
import os
from typing import Optional, Dict, Any

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

with open(os.path.join(DATA_DIR, "emission_factors.json")) as f:
    FACTORS = json.load(f)

with open(os.path.join(DATA_DIR, "city_costs.json")) as f:
    CITY_COSTS = json.load(f)


def get_city_config(city: str) -> Dict[str, Any]:
    return CITY_COSTS.get(city.lower(), CITY_COSTS["other"])


def calc_transport_co2(mode: str, distance_km: float) -> float:
    factor = FACTORS["transport"].get(mode, FACTORS["transport"]["cab_petrol"])
    return round(factor * distance_km, 3)


def calc_transport_cost(mode: str, distance_km: float, city: str) -> float:
    c = get_city_config(city)
    if mode == "metro":
        return round(c["metro_fare_per_km"] * distance_km, 2)
    elif mode == "bus":
        return round(c["bus_fare_flat"], 2)
    elif mode == "auto_cng":
        return round(c["auto_base_fare"] + c["auto_per_km"] * max(0, distance_km - 2), 2)
    elif mode in ["cab_petrol", "cab_cng"]:
        return round(c["cab_base_fare"] + c["cab_per_km"] * max(0, distance_km - 2), 2)
    elif mode in ["bike_petrol", "car_petrol", "car_diesel", "car_cng"]:
        fuel_map = {
            "bike_petrol": (c["petrol_per_litre"], 45),
            "car_petrol": (c["petrol_per_litre"], 15),
            "car_diesel": (c["diesel_per_litre"], 20),
            "car_cng": (c["petrol_per_litre"] * 0.6, 25),
        }
        price, mileage = fuel_map.get(mode, (c["petrol_per_litre"], 15))
        return round((distance_km / mileage) * price, 2)
    elif mode in ["walking", "cycling", "wfh"]:
        return 0.0
    return round(c["cab_per_km"] * distance_km, 2)


def calc_food_co2(meal_type: str, count: float = 1) -> float:
    factor = FACTORS["food_per_meal"].get(meal_type, FACTORS["food_per_meal"]["veg"])
    return round(factor * count, 3)


def calc_electricity_co2(kwh: float) -> float:
    return round(FACTORS["electricity"]["grid_factor_kg_per_kwh"] * kwh, 3)


def calc_electricity_cost(kwh: float, city: str) -> float:
    c = get_city_config(city)
    return round(c["electricity_per_kwh"] * kwh, 2)


def calc_shopping_co2(item_type: str, quantity: float = 1) -> float:
    factor = FACTORS["shopping"].get(item_type, FACTORS["shopping"]["general_per_1000_inr"])
    return round(factor * quantity, 3)


def calc_baseline_monthly_co2(
    diet_type: str,
    electricity_range: str,
    primary_transport: str,
    commute_distance_km: float,
    household_size: int = 1,
) -> float:
    diet_co2 = FACTORS["diet_monthly_baseline_kg"].get(diet_type, 35.0)
    monthly_kwh = FACTORS["electricity_monthly_kwh"].get(electricity_range, 200)
    energy_co2 = calc_electricity_co2(monthly_kwh / max(household_size, 1))
    commute_days = 22
    transport_co2 = calc_transport_co2(primary_transport, commute_distance_km * 2) * commute_days
    return round(diet_co2 + energy_co2 + transport_co2, 2)


def get_metro_alternative(mode: str, distance_km: float, city: str) -> Optional[Dict[str, Any]]:
    c = get_city_config(city)
    if not c.get("has_metro", False):
        return None
    if mode in ["metro", "walking", "cycling", "bus", "wfh"]:
        return None
    current_cost = calc_transport_cost(mode, distance_km, city)
    metro_cost = calc_transport_cost("metro", distance_km, city)
    saving_per_trip = current_cost - metro_cost
    if saving_per_trip <= 5:
        return None
    current_co2 = calc_transport_co2(mode, distance_km)
    metro_co2 = calc_transport_co2("metro", distance_km)
    co2_saved = current_co2 - metro_co2
    monthly_saving = saving_per_trip * 44
    return {
        "alternative": "metro",
        "saving_per_trip_inr": round(saving_per_trip, 2),
        "co2_saved_per_trip_kg": round(co2_saved, 3),
        "monthly_saving_inr": round(monthly_saving, 2),
        "monthly_co2_saved_kg": round(co2_saved * 44, 2),
    }
