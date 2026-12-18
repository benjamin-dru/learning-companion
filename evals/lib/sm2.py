"""Reference SM-2 implementation, written exactly as SKILL.md describes it.

After each answer with score q (1-5):
- q < 3 (fail): Streak = 0, Interval = 1. Ease unchanged.
- q >= 3 (pass): Streak += 1. Interval = 1 if Streak = 1, 6 if Streak = 2,
  otherwise round(previous Interval x Ease). Then Ease = max(1.3, Ease + 0.1 - (5-q)*(0.08 + (5-q)*0.02)).
"""
from decimal import Decimal, ROUND_HALF_UP


def _round_half_up(x: float) -> int:
    return int(Decimal(str(x)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def update(streak: int, ease: float, interval: int, q: int):
    if q < 3:
        return 0, ease, 1
    streak += 1
    if streak == 1:
        interval = 1
    elif streak == 2:
        interval = 6
    else:
        interval = _round_half_up(interval * ease)  # uses the ease from before this answer
    ease = max(1.3, ease + 0.1 - (5 - q) * (0.08 + (5 - q) * 0.02))
    return streak, round(ease, 4), interval


def run(streak: int, ease: float, interval: int, scores):
    for q in scores:
        streak, ease, interval = update(streak, ease, interval, q)
    return {"streak": streak, "ease": round(ease, 2), "interval": interval}
