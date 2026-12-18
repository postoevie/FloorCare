"""Embed chunks from a chunks JSON file and upload them to the Qdrant collection."""

import json
import sys
import uuid
from pathlib import Path

from qdrant_client import QdrantClient, models

COLLECTION_NAME = "floorwash_manuals"
MODEL_NAME = "BAAI/bge-small-en"
PERSIST_PATH = "qdrant_data"


def get_client(persist: bool = True, path: str | Path = PERSIST_PATH) -> QdrantClient:
    """Persisted local client at `path`, or an in-memory one that lives only in this process."""
    return QdrantClient(path=str(path)) if persist else QdrantClient(":memory:")


def ensure_collection(client: QdrantClient) -> None:
    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=client.get_embedding_size(MODEL_NAME),
                distance=models.Distance.COSINE,
            ),  # size and distance are model dependent
        )


def point_id(file_path: str, chunk_id: str) -> str:
    """Same file and chunk always give the same id, so a re-upload overwrites."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"{file_path}#{chunk_id}"))


def upload_chunks(
    chunks_path: str | Path,
    persist: bool = True,
    client: QdrantClient | None = None,
) -> QdrantClient:
    """Upload a chunks JSON file; returns the client for searching in the same process."""
    with open(chunks_path) as file:
        chunks = json.load(file)

    client = client or get_client(persist)
    ensure_collection(client)

    payload = [
        {
            "document": chunk["text"],
            "chunk_id": chunk["id"],
            "file_path": chunk["metadata"]["file_path"],
            "page_start": chunk["metadata"]["page_start"],
            "page_end": chunk["metadata"]["page_end"],
        }
        for chunk in chunks
    ]
    client.upload_collection(
        collection_name=COLLECTION_NAME,
        vectors=[models.Document(text=chunk["text"], model=MODEL_NAME) for chunk in chunks],
        payload=payload,
        ids=[point_id(p["file_path"], p["chunk_id"]) for p in payload],
    )
    return client


if __name__ == "__main__":
    args = sys.argv[1:]
    client = get_client(persist="--memory" not in args)
    for chunks_path in (a for a in args if a != "--memory"):
        upload_chunks(chunks_path, client=client)
        print(f"uploaded {chunks_path}")
    print(f"{COLLECTION_NAME}: {client.count(COLLECTION_NAME).count} points")
