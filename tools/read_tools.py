import json
from pathlib import Path
import csv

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

if __name__ == "__main__":
    print(get_transaction("junho", "j0126"))