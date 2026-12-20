# fleet_utils.py
# Helper utilities for Vossberg Mobility fleet operations.
# Written in 2013. Dead code removed and constant corrected 2026.

MILES_PER_KM = 0.621371   # corrected: 1 km = 0.621371 miles (was wrongly set to 1.609, which is km-per-mile)


def km_to_miles(km: float) -> float:
    """Convert a distance in kilometres to miles."""
    return km * MILES_PER_KM


def format_number(value: float) -> str:
    """Format a number to one decimal place."""
    return f"{value:.1f}"


def format_percent(value: float) -> str:
    """Format a number as a whole-number percentage string."""
    return f"{int(value)}%"
