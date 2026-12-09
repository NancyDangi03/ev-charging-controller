from experiments import RULES

# ---- THE MENU THE CONTROLLER CHOOSES FROM (4 rules, equal power sharing) ----
# Listed calmest first: when two options score almost the same, the earlier one wins.
SMALL_MENU = {
    "FCFS": dict(RULES["FCFS"], share_mode="equal"),
    "Sticky (score)": dict(RULES["Sticky (score)"], share_mode="equal"),
    "Hybrid (30)": dict(RULES["Hybrid (30)"], share_mode="equal"),
    "Re-rank": dict(RULES["Re-rank"], share_mode="equal"),
}


# ---- PARKED: the wider 12-option menu (not used right now) ----
def _build_wide_menu():
    menu = {}
    for share in ("equal", "priority"):
        menu["FCFS | %s" % share] = dict(RULES["FCFS"], share_mode=share)
        menu["Sticky | %s" % share] = dict(RULES["Sticky (score)"], share_mode=share)
        for bonus in (100, 30, 10):
            menu["Hybrid(%d) | %s" % (bonus, share)] = dict(
                RULES["Hybrid (30)"], stick_bonus=bonus, share_mode=share)
        menu["Re-rank | %s" % share] = dict(RULES["Re-rank"], share_mode=share)
    return menu


WIDE_MENU = _build_wide_menu()

# to switch the whole project to the wide menu later, change this one line:
DEFAULT_MENU = SMALL_MENU