from contextlib import contextmanager

TARGET = 80        # policy: stop charging a vehicle when it reaches this %
SLOW_ABOVE = 80    # physics: above this %, charging slows down
FAST_RATE = 0.5    # assumption: %/min at full power below SLOW_ABOVE
SLOW_RATE = 0.2    # assumption: %/min at full power at/above SLOW_ABOVE


def make_step_rate(fast=FAST_RATE, slow=SLOW_RATE, slow_above=SLOW_ABOVE):
    # the original "assumed" model: two speeds with a step at slow_above
    def rate(battery):
        return fast if battery < slow_above else slow
    return rate


# The rate model is any function: battery % -> charging rate in %/min at full power.
# Later, a measured curve (from lab data) can be plugged in the same way.
_rate_model = make_step_rate()


def rate_at(battery):
    return _rate_model(battery)


@contextmanager
def use_rate_model(model):
    # temporarily swap the rate model, e.g.
    #   with use_rate_model(make_step_rate(0.3, 0.12)):
    #       ...run experiments...
    # the original model is always restored afterwards
    global _rate_model
    previous = _rate_model
    _rate_model = model
    try:
        yield
    finally:
        _rate_model = previous


def charge_one_minute(battery, power_fraction=1.0):
    # power_fraction: 1.0 = full speed, 0.5 = half speed
    return min(100, battery + rate_at(battery) * power_fraction)


def minutes_to_reach(start, target):
    # returns how many minutes of charging it takes to get from start to target
    if target > 100:
        return None  # impossible, the battery is capped at 100
    minutes = 0
    while start < target:
        start = charge_one_minute(start)
        minutes = minutes + 1
    return minutes