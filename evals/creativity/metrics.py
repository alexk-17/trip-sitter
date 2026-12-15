from statistics import median


def spread(plain):
    if len(plain) >= 5:
        return max(plain) - min(plain)


def compare(trip, baseline, floor):
    gap = median(trip) - median(baseline) if trip and baseline else None
    if floor is None or min(len(trip), len(baseline)) < 5:
        return gap, "inconclusive"
    if abs(gap) <= floor:
        return gap, "no measurable difference"
    return gap, "better" if gap > 0 else "worse"
