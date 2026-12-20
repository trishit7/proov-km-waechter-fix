# test_km_wachter.py
from km_wachter import needs_service, wear_percent


# --- wear_percent() -----------------------------------------------------------

def test_wear_percent_below_threshold():
    # 7,500 km of 15,000 km = exactly 50% — should NOT trigger the 80% flag.
    assert wear_percent(7500, 15000) == 50.0


def test_wear_percent_at_threshold():
    # 12,000 km of 15,000 km = exactly 80% — right on the boundary.
    assert wear_percent(12000, 15000) == 80.0


def test_wear_percent_overdue():
    # 18,000 km of 15,000 km = 120% — well past the interval.
    assert wear_percent(18000, 15000) == 120.0


def test_wear_percent_sub_interval_is_not_zero():
    # The original bug: integer division made any sub-interval distance report 0%.
    # Ensure a car at 14,900 km reports ~99.3%, not 0%.
    pct = wear_percent(14900, 15000)
    assert 99.0 <= pct <= 100.0


# --- needs_service() ----------------------------------------------------------

def test_almost_due_car_is_flagged():
    # A car at 14,900 of its 15,000 km window is about 99% worn and MUST be flagged.
    assert needs_service({"id": "VOS-4471", "odometer": 14900, "last_service_km": 0}) is True


def test_car_at_exactly_80_percent_is_flagged():
    # 80% is the threshold — a car exactly at it must be flagged (>= not >).
    assert needs_service({"id": "VOS-TEST", "odometer": 12000, "last_service_km": 0}) is True


def test_car_below_80_percent_is_not_flagged():
    # 50% worn — must not be flagged.
    assert needs_service({"id": "VOS-TEST", "odometer": 7500, "last_service_km": 0}) is False


def test_missing_reading_is_not_treated_as_zero():
    # A car with NO last-service reading must not be treated as fully worn.
    assert needs_service({"id": "VOS-7788", "odometer": 92000}) is False
