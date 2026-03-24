from dotenv import load_dotenv
load_dotenv()
from langchain_core.messages import ToolMessage, AIMessage
from langchain_mistralai import ChatMistralAI

llm = ChatMistralAI(model="mistral-large-latest").bind_tools([])

# 1. User prompts
messages = [("user", "What is the memory footprint of worker-service?")]

# 2. Simulate AI triggering 3 distinct tools
ai_msg = AIMessage(
    content="",
    tool_calls=[
        {'name': 'query_prometheus', 'args': {'query': 'p'}, 'id': 'T1'},
        {'name': 'query_loki', 'args': {'query': 'l'}, 'id': 'T2'},
    ]
)
messages.append(ai_msg)

# 3. Simulate tool outputs
messages.append(ToolMessage(content="Prometheus says 500MB", name="query_prometheus", tool_call_id="T1"))
messages.append(ToolMessage(content="Loki says spikes", name="query_loki", tool_call_id="T2"))

print("Invoking Mistral with parallel messages feedback...")
try:
    res = llm.invoke(messages)
    print("Content:", res.content)
except Exception as e:
    import traceback
    traceback.print_exc()
