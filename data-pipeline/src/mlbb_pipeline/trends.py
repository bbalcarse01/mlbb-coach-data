"""Daily win/ban-rate history per rank, so the app can show who is rising or falling."""
from __future__ import annotations

from datetime import datetime

from . import schema as S


def update(prev: S.TrendsFile | None, day: str, stats: dict[str, list[S.HeroStat]], now: datetime,
           keep_days: int) -> S.TrendsFile:
    """Add today's numbers (replacing an earlier run on the same day) and drop days beyond keep_days.

    stats: rank key -> hero stats fetched today. Ranks not in it keep their old history.
    """
    old = {r.key: r for r in (prev.ranks if prev else [])}
    out = []
    for key in [*old, *(k for k in stats if k not in old)]:
        # day -> hero -> (win, ban)
        table: dict[str, dict[int, tuple]] = {}
        if key in old:
            for h in old[key].heroes:
                for d, w, b in zip(old[key].days, h.win, h.ban):
                    if w is not None and b is not None:
                        table.setdefault(d, {})[h.hero_id] = (w, b)
        if key in stats:
            table[day] = {s.hero_id: (round(s.win_rate, 4), round(s.ban_rate, 4)) for s in stats[key]}
        days = sorted(table)[-keep_days:]
        ids = sorted({i for d in days for i in table[d]})
        out.append(S.RankTrend(key=key, days=days, heroes=[
            S.HeroTrend(hero_id=i, win=[table[d].get(i, (None, None))[0] for d in days],
                        ban=[table[d].get(i, (None, None))[1] for d in days]) for i in ids]))
    return S.TrendsFile(generated_at=now, source="mobilelegends.com", ranks=out)
