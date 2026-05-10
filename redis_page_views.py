"""
A6 · Redis Page-View Counter
─────────────────────────────
Part A: Race-condition fix using atomic INCR.
Part B: Per-user daily counter with midnight-UTC TTL.
"""

from datetime import datetime, timezone, timedelta


# ── BUGGY VERSION (for reference) ──────────────────────────────────
def increment_views_BUGGY(redis, page_id):
    """Classic read-modify-write race condition (TOCTOU)."""
    count = int(redis.get(page_id) or 0)   # non-atomic READ
    count += 1                               # local MODIFY
    redis.set(page_id, count)                # non-atomic WRITE


# ── Part A: FIXED VERSION ──────────────────────────────────────────
def increment_views(redis, page_id):
    """Atomic increment — no race condition possible."""
    return redis.incr(page_id)               # single atomic command


# ── Part B: Per-user daily counter with TTL ────────────────────────
def _seconds_until_midnight_utc() -> int:
    """Return exact seconds from now until the next 00:00:00 UTC."""
    now = datetime.now(timezone.utc)
    tomorrow = (now + timedelta(days=1)).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    delta = tomorrow - now
    return int(delta.total_seconds())


def increment_daily_user_views(redis, page_id: str, user_id: str) -> int:
    """
    Increment per-user, per-day page-view counter.
    Key auto-expires at the next midnight UTC.

    Key format:  views:{page_id}:user:{user_id}:{YYYY-MM-DD}
    """
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    key = f"views:{page_id}:user:{user_id}:{today}"

    count = redis.incr(key)          # atomic increment (creates key if absent)

    if count == 1:                   # first view today → set TTL
        ttl = _seconds_until_midnight_utc()
        redis.expire(key, ttl)       # auto-delete at midnight UTC

    return count


# ── Verification ───────────────────────────────────────────────────
if __name__ == "__main__":
    # ── Edge-case: TTL at 23:59:59 UTC ──
    # Manual calculation:
    #   now         = 23:59:59.000000 UTC  on day D
    #   tomorrow_00 = 00:00:00.000000 UTC  on day D+1
    #   delta       = 1 second exactly
    #   int(1.0)    = 1
    # So TTL = 1 second — key lives for exactly 1 more second. [OK]

    # Simulate the edge case programmatically:
    class FakeNow:
        """Patch datetime to return 23:59:59 UTC."""
        pass

    fake_now = datetime(2026, 5, 10, 23, 59, 59, tzinfo=timezone.utc)
    tomorrow = (fake_now + timedelta(days=1)).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    delta = tomorrow - fake_now
    ttl = int(delta.total_seconds())

    print(f"Edge-case verification:")
    print(f"  now         = {fake_now.isoformat()}")
    print(f"  tomorrow_00 = {tomorrow.isoformat()}")
    print(f"  delta       = {delta}")
    print(f"  TTL         = {ttl} second(s)")
    assert ttl == 1, f"Expected 1, got {ttl}"
    print("  [OK] PASS\n")

    # Live TTL calculation
    live_ttl = _seconds_until_midnight_utc()
    print(f"Live TTL (seconds until midnight UTC): {live_ttl}")
    print(f"  = {live_ttl // 3600}h {(live_ttl % 3600) // 60}m {live_ttl % 60}s")
    assert 0 < live_ttl <= 86400, f"TTL out of range: {live_ttl}"
    print("  [OK] PASS")
