import os
from dotenv import load_dotenv
from langchain.tools import tool
from langchain_chroma import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.retrievers.multi_query import MultiQueryRetriever
from langchain_mistralai import ChatMistralAI

base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHROMA_DB_DIR = os.path.join(base_dir, "knowledge_base", "chroma_db")

if os.path.exists(CHROMA_DB_DIR):
    load_dotenv()
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vectorstore = Chroma(persist_directory=CHROMA_DB_DIR, embedding_function=embeddings)
    llm = ChatMistralAI(model="mistral-large-latest")
    retriever_from_llm = MultiQueryRetriever.from_llm(
        retriever=vectorstore.as_retriever(), llm=llm
    )
else:
    retriever_from_llm = None

@tool
def search_knowledge_base(query: str):
    """Search the Vector DB for runbooks, SOPs, and troubleshooting guides based on the query."""
    if not retriever_from_llm:
        return "Error: Chroma DB vectorstore not initialized. Please run the ingest script first."

    try:
        results = retriever_from_llm.invoke(query)
        if not results:
            return "No relevant runbooks or SOPs found in the knowledge base."
        
        snippets = []
        for doc in results[:3]:
            snippets.append(f"Source: {doc.metadata.get('source', 'Unknown')}\nContent: {doc.page_content}")
            
        return "\n\n---\n\n".join(snippets)
    except Exception as e:
        return f"Error retrieving from Chroma DB: {e}"
