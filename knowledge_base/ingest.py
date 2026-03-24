import os
import glob
from langchain_community.document_loaders import TextLoader
from langchain_chroma import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

KNOWLEDGE_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHROMA_DB_DIR = os.path.join(KNOWLEDGE_BASE_DIR, "chroma_db")

def ingest_documents():
    markdown_files = glob.glob(os.path.join(KNOWLEDGE_BASE_DIR, "*.md"))
    if not markdown_files:
        print("No markdown files found to ingest.")
        return

    documents = []
    for file_path in markdown_files:
        loader = TextLoader(file_path)
        documents.extend(loader.load())

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = text_splitter.split_documents(documents)
    print(f"Split {len(documents)} documents into {len(chunks)} chunks.")

    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_DB_DIR
    )
    print(f"Documents successfully ingested into Chroma DB at {CHROMA_DB_DIR}")

if __name__ == "__main__":
    ingest_documents()
