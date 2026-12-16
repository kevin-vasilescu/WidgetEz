# Formulas and worked examples

All examples below are hand-calculated.

## Daily goal

`raw = weightKg * 35 + activityMinutes * 12`
`goal = ceil(round(raw / 50, 9)) * 50`, then clamped to [1000, 6000]. A goal override, when set, wins.

| Weight | Activity | Raw | Goal |
| --- | --- | --- | --- |
| 70 kg | 0 min | 2450 | 2450 |
| 70 kg | 45 min | 2990 | 3000 |
| 72.5 kg | 0 min | 2537.5 | 2550 |
| 60 kg | 0 min | 2100 | 2100 |
| 20 kg | 0 min | 700 | 1000 (clamped) |
| 200 kg | 0 min | 7000 | 6000 (clamped) |

Invalid input: weight that is not finite, at most 0, or above 300; activity below 0 or above 600.

## Units

1 US fl oz = 29.5735295625 ml. Volumes are stored as whole ml. 8 fl oz = 237 ml, 12 fl oz = 355 ml, 16 fl oz = 473 ml.

## Formatting

Metric: below 1000 ml shows `N ml`; otherwise liters rounded half up to 2 decimals, trailing zeros trimmed (`1.23 L`, `1.5 L`, `2 L`). Imperial: fl oz rounded half up to 1 decimal, trailing `.0` trimmed (`41.4 fl oz`, `8 fl oz`).

## Progress

progress = intake / goal capped to [0, 1]; percent = round half up of intake / goal * 100, not capped; remaining = max(0, goal - intake). Example: 2700 of 2450 gives progress 1.0, percent 110%, remaining 0.

## Streaks

A day is met when its total is at least the goal. If today is met, count consecutive met days ending today; otherwise count those ending yesterday. Example with goal 2000 and totals 2100, 2000, 1999, 2500, 2000, 500 (last day is today): current streak 2, best streak 2.

## Reminder pacing

With wake window 07:00-23:00, glass 250 ml, goal 2450 ml: at 14:00 with 800 ml logged, remaining is 1650, hours left 9, rate 183.333 ml/h, interval 81.818 rounds to 82 minutes, next reminder 15:22. Interval is clamped to 30-180 minutes. No reminder once the goal is met or if the next time falls after wake end.
