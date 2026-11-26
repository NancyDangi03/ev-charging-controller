PLUG_KW = 7   # assumption: what one plug can deliver at full speed


def share_power(vans, limit_kw, mode="equal"):
    # returns one power fraction (0 to 1) per van, in the same order as vans.
    # For mode "priority", vans must already be sorted with the most important first.
    n = len(vans)
    if n == 0:
        return []
    if limit_kw is None or n * PLUG_KW <= limit_kw:
        return [1.0] * n                       # enough power for everyone
    if mode == "equal":
        return [limit_kw / (n * PLUG_KW)] * n  # everyone gets the same slice
    fractions = []                             # "priority": fill from the top
    left = limit_kw
    for v in vans:
        give = min(PLUG_KW, left)
        fractions.append(give / PLUG_KW)
        left = left - give
    return fractions