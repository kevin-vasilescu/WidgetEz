"""Independent re-computation of the worked examples. Does not import droplet_api.

Run: python tools/independent_check.py
Exit code 0 when every example agrees, 1 otherwise.
"""

from __future__ import annotations

import json
import math
import sys
from datetime import date, datetime, timedelta, timezone
from fractions import Fraction
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
OZ = Fraction("29.5735295625")
failures: list[str] = []


def check(label: str, got: object, expected: object) -> None:
    if got != expected:
        failures.append(f"{label}: computed {got!r}, expected {expected!r}")


def half_up(x: Fraction) -> int:
    return math.floor(x + Fraction(1, 2))


def goal(weight: str, minutes: int) -> int:
    raw = Fraction(weight) * 35 + minutes * 12
    return max(1000, min(6000, math.ceil(raw / 50) * 50))


def trim(whole: int, frac: int, digits: int) -> str:
    if frac == 0:
        return str(whole)
    return f"{whole}.{frac:0{digits}d}".rstrip("0")


def fmt(ml: Fraction, imperial: bool) -> str:
    n = half_up(ml)
    if not imperial:
        if n < 1000:
            return f"{n} ml"
        cl = (n + 5) // 10
        return trim(cl // 100, cl % 100, 2) + " L"
    tenths = half_up(Fraction(n) / OZ * 10)
    return trim(tenths // 10, tenths % 10, 1) + " fl oz"


def day_key(instant: datetime, zone: str, start_hour: int) -> str:
    local = instant.astimezone(ZoneInfo(zone))
    d = local.date()
    if local.hour < start_hour:
        d -= timedelta(days=1)
    return d.isoformat()


def reminder(now_h: float, intake: int, goal_ml: int = 2450, glass: int = 250) -> str | None:
    remaining = goal_ml - intake
    if remaining <= 0 or now_h >= 23:
        return None
    eff = max(Fraction(now_h).limit_denominator(100), Fraction(7))
    rate = Fraction(remaining) / (23 - eff)
    minutes = min(180, max(30, half_up(Fraction(glass) / rate * 60)))
    nxt = eff * 60 + minutes
    if nxt > 23 * 60:
        return None
    return f"{int(nxt) // 60:02d}:{int(nxt) % 60:02d}"


def main() -> int:
    vectors = json.loads((ROOT / "spec" / "hydration_vectors.json").read_text(encoding="utf-8"))
    for row in vectors["goal"]:
        check(f"goal {row}", goal(str(row["weightKg"]), row["activityMinutes"]), row["expected"])
    for row in vectors["ozToMl"]:
        check(f"oz {row}", half_up(Fraction(row["floz"]) * OZ), row["expected"])
    for row in vectors["formatMetric"]:
        check(f"metric {row}", fmt(Fraction(row["ml"]), False), row["expected"])
    for row in vectors["formatImperial"]:
        check(f"imperial {row}", fmt(Fraction(row["ml"]), True), row["expected"])
    check("250 ml in fl oz", round(float(Fraction(250) / OZ), 4), 8.4535)
    check("999.5 ml", fmt(Fraction("999.5"), False), "1 L")
    check("percent 800/2450", half_up(Fraction(800, 2450) * 100), 33)
    check("percent 2700/2450", half_up(Fraction(2700, 2450) * 100), 110)

    def utc(s: str) -> datetime:
        return datetime.fromisoformat(s).replace(tzinfo=timezone.utc)

    ny = "America/New_York"
    check("ny 03:59", day_key(utc("2025-03-10T07:59:00"), ny, 4), "2025-03-09")
    check("ny 04:00", day_key(utc("2025-03-10T08:00:00"), ny, 4), "2025-03-10")
    check("ny spring 03:30", day_key(utc("2025-03-09T07:30:00"), ny, 4), "2025-03-08")
    check("ny spring 04:00", day_key(utc("2025-03-09T08:00:00"), ny, 4), "2025-03-09")
    check("ny fall first 01:30", day_key(utc("2025-11-02T05:30:00"), ny, 4), "2025-11-01")
    check("ny fall second 01:30", day_key(utc("2025-11-02T06:30:00"), ny, 4), "2025-11-01")
    check("ny start hour 0", day_key(utc("2025-03-10T04:00:00"), ny, 0), "2025-03-10")
    kol = "Asia/Kolkata"
    check("kolkata 03:59", day_key(utc("2025-03-10T22:29:00"), kol, 4), "2025-03-10")
    check("kolkata 04:00", day_key(utc("2025-03-10T22:30:00"), kol, 4), "2025-03-11")

    check("reminder 14:00", reminder(14, 800), "15:22")
    check("reminder 06:00", reminder(6, 0), "08:38")
    check("reminder clamp max", reminder(14, 2400), "17:00")
    check("reminder clamp min", reminder(22, 1450), "22:30")
    check("reminder after wake end", reminder(22.75, 1450), None)
    check("reminder goal met", reminder(14, 2450), None)

    goal_s = 2000
    totals = {5: 2100, 6: 2000, 7: 1999, 8: 2500, 9: 2000, 10: 500}
    met = sorted(d for d, t in totals.items() if t >= goal_s)
    cur, d = 0, 9
    while d in met:
        cur, d = cur + 1, d - 1
    best = run = 0
    prev = None
    for d in met:
        run = run + 1 if prev is not None and d == prev + 1 else 1
        best, prev = max(best, run), d
    check("streak current", cur, 2)
    check("streak best", best, 2)
    assert date(2025, 3, 10).isoformat() == "2025-03-10"

    for line in failures:
        print("MISMATCH", line)
    print("mismatches:", len(failures))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
