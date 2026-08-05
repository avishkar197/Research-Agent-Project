import chromadb

from app.core.config import get_settings


def store_research(run_id: str, topic: str, report: str) -> None:
    client = chromadb.PersistentClient(path=get_settings().chroma_path)
    collection = client.get_or_create_collection("research_reports")
    collection.upsert(ids=[run_id], documents=[report], metadatas=[{"topic": topic}])

