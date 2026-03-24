from dotenv import load_dotenv
load_dotenv()
from langchain_core.messages import ToolMessage
from langchain_mistralai import ChatMistralAI
from agent.tools.prometheus_tool import query_prometheus
from agent.tools.loki_tool import query_loki
from agent.tools.rag_tool import search_knowledge_base

llm = ChatMistralAI(model="mistral-large-latest").bind_tools([query_prometheus, query_loki, search_knowledge_base])
messages = [("user", "What is the memory footprint of worker-service?")]

res = llm.invoke(messages)
messages.append(res)
print("First response:", getattr(res, "tool_calls", []))

# Simulate answering the tool
if hasattr(res, "tool_calls") and res.tool_calls:
    for call in res.tool_calls:
        print(f"Executing {call['name']} with {call['args']} - ID: {call['id']}")
        # Fake result
        tool_msg = ToolMessage(content="Memory footprint is 500MB", name=call["name"], tool_call_id=call["id"])
        messages.append(tool_msg)

print("Invoking LLM again with history...")
try:
    res2 = llm.invoke(messages)
    print("Second response:", res2.content)
except Exception as e:
    import traceback
    traceback.print_exc()
