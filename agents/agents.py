from dotenv import load_dotenv
from deepagents import create_deep_agent

from runtime.replay import replay
from tools.read_tools import get_transaction

load_dotenv()  # .env의 API 키와 LangSmith 설정 읽기

agent = create_deep_agent(
    model="anthropic:claude-opus-5-5",
    tools=[get_transaction],
    system_prompt=(
        "너는 꼭 필요할 때만 말하는 개인 금융 비서야. "
        "결제 이벤트를 받으면 거래를 조회하고, "
        "speak 또는 silent 중 하나와 그 이유를 한 문장으로 답해."
    ),
)

if __name__ == "__main__":
    event = next(e for e in replay() if e["id"] == "e008")
    result = agent.invoke({"messages": [{"role": "user", "content": str(event)}]})
    print(result["messages"][-1].text)  # 마지막 메시지 = 최종 답