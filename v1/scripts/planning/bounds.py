"""Planning arithmetic, independent of any RTL or competition workload."""
from decimal import Decimal as D, ROUND_HALF_UP
from math import isqrt
from random import Random
import json


def regional(valid, t, limit, lo, hi):
    if not valid:
        return D(0)
    if t > limit:
        return D(10)
    if not 0 < lo <= t <= hi <= limit:
        raise ValueError("invalid regional peer times")
    return D(70) if lo == hi else 20 + D(50) * (hi - t) / (hi - lo)


def national(times, lo=None, hi=None):
    if len(times) != 9 or any(t is not None and t <= 0 for t in times):
        raise ValueError("provide nine positive integer times or None for invalid")
    valid = [t for t in times if t is not None]
    if len(valid) != 9:
        return D(2 * len(valid))
    if not 0 < lo <= sum(valid) <= hi:
        raise ValueError("invalid national peer times")
    pts = D(60) if lo == hi else 18 + D(42) * (hi - sum(valid)) / (hi - lo)
    return pts.quantize(D(".01"), rounding=ROUND_HALF_UP)


def sample(seed, n):
    # Count disjoint zero triples in the 25 fractional quotient/root bits.
    # This uses exact integers, not a recurrence, scheduler or latency model.
    rng = Random(seed)
    unit = 1 << 23
    hits = [0, 0]
    covered = [0, 0]
    for _ in range(n):
        a, b = (rng.randrange(unit, unit * 2) for _ in range(2))
        q = (a << (25 + (a < b))) // b
        root = isqrt(a << (27 + rng.randrange(2)))
        for j, x in enumerate((q, root)):
            if x.bit_length() != 26:
                raise ArithmeticError(x)
            cnt = format(x, "026b")[1:].count("000")
            hits[j] += cnt
            covered[j] += int(cnt > 0)
    return dict(seed=seed, n=n, div_sqrt_triples=hits, with_triples=covered,
                mean_potential_digit_steps_saved=[2 * x / n for x in hits])


def main():
    cases = [
        (regional(False, 1, 100, 1, 2), 0), (regional(True, 101, 100, 1, 2), 10),
        (regional(True, 100, 100, 50, 100), 20), (regional(True, 60, 100, 60, 60), 70),
        (regional(True, 75, 100, 50, 100), 45), (national([1]*8 + [None]), 16),
        (national([None]*9), 0), (national([1]*9, 9, 9), 60),
        (national([1]*9, 9, 18), 60), (national([2]*9, 9, 18), 18),
        (national([2]*9, 9, 27), 39)]
    if any(a != b for a, b in cases):
        raise ArithmeticError(cases)
    # cycles per retired instruction = base + mispredict + serial data + exposed long op
    scenarios = {}
    for name, base, penalty, exposed, mhz in (
            ("A", 1, 3, 1, 220), ("B", 1, 4, .58, 210), ("C", .78, 5, .50, 180)):
        cpi = base + .15 * .1 * penalty + .30 * .04 * 20 + .05 * 10 * exposed
        scenarios[name] = dict(mhz=mhz, cpi=round(cpi, 4), ipc=round(1/cpi, 4),
                               ms_per_million=round(1000*cpi/mhz, 4))
    print(json.dumps(dict(score_checks=len(cases), scenarios=scenarios,
                          exact_digits=sample(20261212, 65536)), indent=2))


if __name__ == "__main__":
    main()
