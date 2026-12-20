import json
from pathlib import Path

#OUT_PATH = Path(__file__).resolve().parent.parent / "data" / "transactions"
EVENTS_PATH = Path(__file__).resolve().parent.parent / "events" / "eval_month.jsonl"
VISIBLE = ["id", "user_id", "at", "trigger", "tx_id"]  # 에이전트가 봐도 되는 필드

def replay(path=EVENTS_PATH):
    lines = path.read_text("utf-8").splitlines()
    events = [json.loads(line) for line in lines if line.strip()]
    events.sort(key=lambda e: e["at"])  # 날짜순
    for event in events:
        yield {key: event[key] for key in VISIBLE}  # 정답은 빼고 전달


if __name__ == "__main__":
    for event in replay():
        print(event["at"], event["user_id"], event["trigger"], event["tx_id"])
        # 나중에는 여기서: gates 통과 → 에이전트 호출

