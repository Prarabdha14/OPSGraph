from dotenv import load_dotenv
load_dotenv()
from langchain_core.messages import ToolMessage, AIMessage
from langchain_mistralai import ChatMistralAI
from langchain_mistralai.chat_models import _convert_message_to_mistral_chat_message

llm = ChatMistralAI(model="mistral-large-latest").bind_tools([])

ai_msg = AIMessage(
    content="",
    tool_calls=[
        {'name': 'query_prometheus', 'args': {'query': 'p'}, 'id': 'T12345678'},
    ]
)
tool_msg = ToolMessage(content="Prometheus says 500MB", name="query_prometheus", tool_call_id="T12345678")

print("AI MSG CONVERTED:", _convert_message_to_mistral_chat_message(ai_msg))
print("TOOL MSG CONVERTED:", _convert_message_to_mistral_chat_message(tool_msg))
