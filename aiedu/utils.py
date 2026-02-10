from __future__ import annotations

import datetime as dt
import random
import string


def now_iso() -> str:
    return dt.datetime.now(dt.UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def week_start_iso() -> str:
    today = dt.date.today()
    monday = today - dt.timedelta(days=today.weekday())
    return monday.isoformat()


def make_id(prefix: str, length: int = 8) -> str:
    token = "".join(random.choices(string.ascii_lowercase + string.digits, k=length))
    return f"{prefix}_{token}"
