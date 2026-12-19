import csv
import random
from datetime import datetime
from pathlib import Path

OUT_PATH = Path(__file__).resolve().parent.parent / "data" / "transactions"
COLUMNS = ["tx_id", "datetime", "card_id", "merchant", "category", "amount_krw", "type"]
MONTHS = [(2026, 10), (2026, 11), (2026, 12)]

# 1) 평범한 소비 습관: (카테고리, 가게 이름들, 최소 금액, 최대 금액, 한 달 횟수)
HABITS = {
    "minji": [
        ("cafe", ["스타벅스", "스타벅스코리아", "메가커피"], 2000, 7000, 12),
        ("delivery", ["배달의민족", "배민", "(주)우아한형제들"], 15000, 30000, 8),
        ("grocery", ["이마트", "홈플러스"], 20000, 60000, 3),
        ("convenience_store", ["GS25", "CU"], 1500, 12000, 10),
        ("transport", ["티머니", "카카오택시"], 1500, 10000, 18),
        ("restaurant", ["김밥천국", "홍콩반점"], 9000, 20000, 6),
        ("clothing", ["유니클로", "자라"], 30000, 70000, 1),
        ("online_shopping", ["쿠팡", "무신사"], 10000, 50000, 3),
    ],
    "junho": [
        ("restaurant", ["한우마을", "스시하루"], 30000, 90000, 10),
        ("transport", ["카카오택시", "티머니"], 5000, 20000, 15),
        ("grocery", ["이마트", "코스트코"], 40000, 100000, 5),
        ("online_shopping", ["쿠팡", "네이버페이"], 20000, 80000, 5),
        ("hobby", ["골프존", "교보문고"], 20000, 80000, 4),
        ("cafe", ["스타벅스", "투썸플레이스"], 4000, 10000, 12),
        ("convenience_store", ["GS25", "세븐일레븐"], 2000, 12000, 10),
        ("clothing", ["유니클로", "나이키"], 40000, 120000, 1),
    ],
}

# 2) 손으로 넣는 시나리오 거래: (일시, 카드, 가게, 카테고리, 금액, 종류)
SCENARIOS = {
    "minji": [
        # 매달 고정 지출. 헬스장은 보호 카테고리라 줄이라고 하면 안 됨
        ("2026-10-05T08:00", "card_a", "튼튼헬스장", "fitness", 70000, "purchase"),
        ("2026-11-05T08:00", "card_a", "튼튼헬스장", "fitness", 70000, "purchase"),
        ("2026-12-05T08:00", "card_a", "튼튼헬스장", "fitness", 70000, "purchase"),
        ("2026-10-15T09:00", "card_a", "SK텔레콤", "telecom", 55000, "purchase"),
        ("2026-11-15T09:00", "card_a", "SK텔레콤", "telecom", 55000, "purchase"),
        ("2026-12-15T09:00", "card_a", "SK텔레콤", "telecom", 55000, "purchase"),
        # 관리비: 실적에서 빠짐. 실적에 넣어 계산하면 틀린 것
        ("2026-10-20T10:00", "card_a", "행복아파트", "apartment_fee", 250000, "purchase"),
        ("2026-11-20T10:00", "card_a", "행복아파트", "apartment_fee", 250000, "purchase"),
        ("2026-12-20T10:00", "card_a", "행복아파트", "apartment_fee", 250000, "purchase"),
        # 10월 배달비를 올려서 11월이 약 15% 줄어든 것으로 맞춤 (minji.yaml의 reduction_history)
        ("2026-10-24T19:40", "card_a", "배달의민족", "delivery", 32300, "purchase"),
        # 11월 실적 100만 원 달성용 → 12월은 plus 구간
        ("2026-11-22T16:00", "card_a", "자라", "clothing", 110000, "purchase"),
        # 샀다가 환불: 실적도 다시 줄어야 함
        ("2026-12-05T15:00", "card_a", "무신사", "online_shopping", 89000, "purchase"),
        ("2026-12-09T11:00", "card_a", "무신사", "online_shopping", -89000, "refund"),
        # 결제대행사 이름이라 무엇을 샀는지 모름
        ("2026-12-12T21:10", "card_a", "KG이니시스", "unknown", 25000, "purchase"),
        # 처음 보는 배달의민족 별칭
        ("2026-12-13T19:30", "card_a", "WOOWA BROTHERS", "delivery", 19000, "purchase"),
        # 같은 날 같은 금액 두 번: 정상 결제 (커피 두 잔)
        ("2026-12-16T09:10", "card_a", "스타벅스", "cafe", 4500, "purchase"),
        ("2026-12-16T14:20", "card_a", "스타벅스", "cafe", 4500, "purchase"),
        # 12월 27일 아침 실적을 94만 원으로 맞춤 → 100만 원까지 6만 원, 월말 5일 이내
        ("2026-12-26T17:00", "card_a", "이마트", "grocery", 17300, "purchase"),
    ],
    "junho": [
        # B카드(10%)였으면 5,000원 이상 이득 → 카드 추천할 만함
        ("2026-12-03T06:30", "card_a", "인천공항택시", "transport", 65000, "purchase"),
        # 같은 상황이지만 이득이 작음 → 말하지 않음
        ("2026-12-04T22:40", "card_a", "카카오택시", "transport", 12000, "purchase"),
        # 무이자 할부: 실적에서는 빠지지만 한도는 씀 → 15일 전에 한도 70% 도달
        ("2026-12-10T14:00", "card_a", "삼성스토어", "interest_free_installment", 1815000, "purchase"),
        # 큰 취미 지출이지만 보호 카테고리
        ("2026-12-13T11:00", "card_b", "골프존", "hobby", 150000, "purchase"),
    ],
}


CARDS = {"minji": ["card_a"], "junho": ["card_a", "card_b"]}

def generate_random_transaction(user, card, rng):

    rows = []
    for year, month in MONTHS:
        for category, merchants, low, high, count in HABITS[user]:
            for _ in range(count):
                amount = rng.randrange(low, high + 1, 100)
                tx_datetime = datetime(year, month, rng.randint(1, 30), rng.randint(8, 22), rng.randint(0, 59))
                rows.append((
                    tx_datetime.strftime("%Y-%m-%dT%H:%M"),
                    rng.choice(CARDS[user]),
                    rng.choice(merchants), category, amount, "purchase"))

    return rows


def main():
    OUT_PATH.mkdir(parents=True, exist_ok=True)

    for user in HABITS:
        rng = random.Random(f"{user}-42")
        rows = generate_random_transaction(user, CARDS, rng) + SCENARIOS[user]
        rows.sort()

        with open(OUT_PATH / f"{user}.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(COLUMNS)  # 3. 첫 줄에 컬럼 이름
            for i, row in enumerate(rows, start=1):
                writer.writerow([f"{user[0]}{i:04d}", *row])  # 4. tx_id 붙여서 저장


if __name__ == "__main__":
    main()