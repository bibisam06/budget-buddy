import json
from pathlib import Path
import csv
import yaml

ROOT = Path(__file__).resolve().parent.parent

def get_transaction(user_id: str, tx_id: str) -> dict | None:
    """결제 한 건의 시각, 카드, 가게, 카테고리, 금액을 조회한다."""
    path = ROOT / "data" / "transactions" / f"{user_id}.csv"
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):  # CSV 한 줄씩 딕셔너리로
            if row["tx_id"] == tx_id:
                return row
    return None  # 못 찾으면 None


def load_transactions(user_id, at):
    path = ROOT / "data" / "transactions" / f"{user_id}.csv"
    with path.open(encoding="utf-8") as f:
        return [row for row in csv.DictReader(f) if row["datetime"] <= at]


def get_profile(user_id: str) -> dict:
    """사용자의 우선순위, 저축 목표, 보호 카테고리, 알림 기준을 조회한다."""
    path = ROOT / "profiles" / f"{user_id}.yaml"
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f)   # YAML → 딕셔너리


def get_tier_progress(user_id: str, card_id: str, at: str) -> dict:
    """at 시각까지 이번 달 카드 실적과, 적립 구간별로 남은 금액을 계산한다."""
    rules = json.loads((ROOT / "data" / "card_rules.json").read_text(encoding="utf-8"))
    card = rules["cards"][card_id]

    total = 0
    for tx in load_transactions(user_id, at):
        if tx["card_id"] != card_id:                              # 다른 카드면 건너뛰기
            continue
        if tx["datetime"][:7] != at[:7]:                          # 이번 달이 아니면 건너뛰기
            continue
        if tx["category"] in card["excluded_from_performance"]:   # 관리비 등 실적 제외
            continue
        total += int(tx["amount_krw"])                            # 환불은 음수라 저절로 빠짐

    remaining = {}
    for tier in card["tiers"]:
        remaining[tier["id"]] = max(0, tier["min_prev_month_krw"] - total)

    return {"performance_krw": total, "remaining_krw": remaining}

if __name__ == "__main__":
    #print(get_transaction("junho", "j0126"))
    print(get_profile("minji")["priority"])   # savings_first
    print(get_profile("junho")["priority"])   # benefits_first