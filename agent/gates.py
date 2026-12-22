# agent/gates.py
import calendar
from datetime import datetime

from tools.read_tools import get_tier_progress


def days_left(at):
    """이번 달 말일까지 남은 날수를 계산한다."""
    d = datetime.fromisoformat(at)
    last_day = calendar.monthrange(d.year, d.month)[1]  # 12월이면 31
    return last_day - d.day

# runtime/gates.py
def tier_gap_gate(event, profile):
    """실적 구간 얘기를 꺼낼 만한 상황인지 확인한다."""
    tracking = profile["performance_tracking"]
    if not tracking["enabled"]:
        return None
    if profile["priority"] == "savings_first":
        return None                      # 민지는 여기서 끝
    if days_left(event["at"]) > profile["thresholds"]["urgent_days_before_month_end"]:
        return None                      # 아직 급하지 않음
    progress = get_tier_progress(event["user_id"], "card_a", event["at"])
    gap = progress["remaining_krw"][tracking["target_tier"]]
    return {"topic": "tier_gap", "gap_krw": gap} if gap > 0 else None


if __name__ == "__main__":
    from tools.read_tools import get_profile

    for user_id in ["junho", "minji"]:
        event = {"user_id": user_id, "at": "2026-12-27T09:00"}
        print(user_id, tier_gap_gate(event, get_profile(user_id)))