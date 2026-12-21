from dotenv import load_dotenv
from deepagents import create_deep_agent

from runtime.replay import replay
from tools.read_tools import get_transaction, get_tier_progress

load_dotenv()  # .env의 API 키와 LangSmith 설정 읽기

from tools.read_tools import get_profile, get_transaction
tools=[get_transaction, get_profile, get_tier_progress]

agent = create_deep_agent(
    model="anthropic:claude-opus-5-5",
    tools=tools,
    system_prompt=(
        "너는 꼭 필요할 때만 말하는 개인 금융 비서야. "
        "이벤트를 받으면 사용자 프로필과 카드 실적을 조회하고, "
        "tx_id가 있으면 그 거래도 조회해. "
        "priority가 savings_first면 구간을 채우려고 더 쓰라고 권하지 마. "
        "speak 또는 silent 중 하나와 그 이유를 한 문장으로 답해."
    ),
)

if __name__ == "__main__":
    for event in replay():
        if event["id"] in ["e074", "e075"]:
            result = agent.invoke({"messages": [{"role": "user", "content": str(event)}]})
            print(event["user_id"], "→", result["messages"][-1].text)