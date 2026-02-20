import os
from datetime import datetime, timezone
from typing import Any, Dict
from uuid import uuid4

from azure.cosmos import CosmosClient, PartitionKey, exceptions  # azure-cosmos
from dotenv import load_dotenv

load_dotenv()

COSMOS_ENDPOINT = os.getenv("COSMOS_ENDPOINT", "").strip()
COSMOS_KEY = os.getenv("COSMOS_KEY", "").strip()
COSMOS_DATABASE = os.getenv("COSMOS_DATABASE", "appdb").strip()
COSMOS_CONTAINER = os.getenv("COSMOS_CONTAINER", "users").strip()
COSMOS_PARTITION_KEY = os.getenv("COSMOS_PARTITION_KEY", "/userId").strip()

if not COSMOS_ENDPOINT or not COSMOS_KEY:
    raise RuntimeError("Missing COSMOS_ENDPOINT or COSMOS_KEY env vars")

_client = CosmosClient(COSMOS_ENDPOINT, credential=COSMOS_KEY)
_db = _client.create_database_if_not_exists(id=COSMOS_DATABASE)

# create container if not exists (partition key must match what you intend to use)
_container = _db.create_container_if_not_exists(
    id=COSMOS_CONTAINER,
    partition_key=PartitionKey(path=COSMOS_PARTITION_KEY),
    offer_throughput=400,  # adjust RU/s; optional
)

def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

def upsert_user_profile(name: str, age: int, gender: str, user_id: str | None = None) -> Dict[str, Any]:
    """
    Upserts a user profile document into Cosmos DB.
    Uses container.upsert_item() which replaces existing item if it already exists. :contentReference[oaicite:2]{index=2}
    """
    uid = user_id or str(uuid4())
    now = _now_iso()

    # IMPORTANT:
    # - Cosmos items must have an 'id' field (string)
    # - Your partition key field must be present (here we use userId)
    doc = {
        "id": uid,
        "partitionkey": uid,  # not strictly needed if partition key is /userId, but good to be explicit
        "userId": uid,         # keep partition key stable
        "name": name,
        "age": age,
        "gender": gender,
        "updatedAt": now,
    }

    # If it doesn't exist, set createdAt
    try:
        existing = _container.read_item(item=uid, partition_key=uid)
        doc["createdAt"] = existing.get("createdAt", now)
    except exceptions.CosmosResourceNotFoundError:
        doc["createdAt"] = now

    saved = _container.upsert_item(doc)
    return saved
