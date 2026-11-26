from battery import charge_one_minute, TARGET
from scoring import rank_fleet
from power import PLUG_KW, share_power


def run_one_minute(fleet, now_minute, num_chargers, sticky=True, stick_bonus=0, rank_function=rank_fleet, station_limit_kw=None, share_mode="equal"):
    # 1. departures first
    for v in fleet:
        if not v["left"] and now_minute >= v["departure_minute"]:
            v["left"] = True
            v["plugged"] = False
            v["final_battery"] = v["battery"]

    # 2. who is here, still present, and still needs charge
    needs_charge = [v for v in fleet
                    if v["arrival_minute"] <= now_minute
                    and not v["left"]
                    and v["battery"] < TARGET]

    # 3. sticky (holders keep plugs) or re-rank / hybrid (everyone is ranked)
    if sticky:
        holding = [v for v in needs_charge if v["plugged"]]
        not_plugged = [v for v in needs_charge if not v["plugged"]]
    else:
        holding = []
        not_plugged = needs_charge

    free_plugs = max(0, num_chargers - len(holding))
    ranked_others = rank_function(not_plugged, now_minute, stick_bonus)

    charging_now = holding + ranked_others[:free_plugs]
    waiting = ranked_others[free_plugs:]

    # 4. charge the vehicles on plugs, add waiting time for the rest
    for v in fleet:
        v["kw_now"] = 0.0                  # nobody draws power unless they charge below

    ordered = rank_function(charging_now, now_minute, stick_bonus)   # most important first
    fractions = share_power(ordered, station_limit_kw, share_mode)
    for v, fraction in zip(ordered, fractions):
        v["battery"] = charge_one_minute(v["battery"], fraction)
        v["kw_now"] = fraction * PLUG_KW
        v["plugged"] = v["battery"] < TARGET
        if fraction == 0:                      # holding a plug but getting no power = waiting
            v["waiting_min"] = v["waiting_min"] + 1
            v["plugged"] = False

    for v in waiting:
        v["waiting_min"] = v["waiting_min"] + 1
        v["plugged"] = False

    return charging_now + waiting, charging_now, waiting


def finish_day(fleet):
    # vehicles still at the station when the run ends: record where they stand
    for v in fleet:
        if not v["left"]:
            v["left"] = True
            v["plugged"] = False
            v["final_battery"] = v["battery"]


def run_day(fleet, start, end, num_chargers, sticky, stick_bonus, rank_function=rank_fleet,
            station_limit_kw=None, share_mode="equal"):
    for minute in range(start, end):
        run_one_minute(fleet, minute, num_chargers,
                       sticky=sticky, stick_bonus=stick_bonus, rank_function=rank_function,
                       station_limit_kw=station_limit_kw, share_mode=share_mode)
        total_kw = sum(v["kw_now"] for v in fleet)
        if station_limit_kw is not None:
            assert total_kw <= station_limit_kw + 0.0001, "power limit broken at minute %d" % minute
    finish_day(fleet)
    return fleet