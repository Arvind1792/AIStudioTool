
import os
import re
from datetime import datetime, timezone
from typing import Optional, Union
from dotenv import load_dotenv
from azure.cosmos import CosmosClient, PartitionKey, exceptions
from app.models import (
    TechniqueDocIn, ToolDocIn, PlatformDocIn, LanguageFrameworkDocIn,
    RadarDocOut, Status,
)
from app.search_repo import index_blip

load_dotenv()

COSMOS_ENDPOINT = os.getenv("COSMOS_ENDPOINT", "").strip()
COSMOS_KEY = os.getenv("COSMOS_KEY", "").strip()
COSMOS_DATABASE = os.getenv("COSMOS_DATABASE", "appdb").strip()
COSMOS_CONTAINER = os.getenv("COSMOS_CONTAINER", "radar-blips").strip()

if not COSMOS_ENDPOINT or not COSMOS_KEY:
    raise RuntimeError("Missing COSMOS_ENDPOINT or COSMOS_KEY env vars")

_client = CosmosClient(COSMOS_ENDPOINT, credential=COSMOS_KEY)
_db = _client.create_database_if_not_exists(id=COSMOS_DATABASE)
_container = _db.create_container_if_not_exists(
    id=COSMOS_CONTAINER,
    partition_key=PartitionKey(path="/partitionKey"),
)

# ✅ Union type covering all four typed input models
RadarDocIn = Union[TechniqueDocIn, ToolDocIn, PlatformDocIn, LanguageFrameworkDocIn]


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def upsert_radar_doc(payload: RadarDocIn, updated_by: Optional[str] = None) -> RadarDocOut:
    """Upsert a radar blip document into Cosmos DB and index into Azure AI Search."""

    doc_id = f"{payload.projectId}-{payload.quadrantType.value}"
    partition_key = payload.projectId
    now = _now_iso()

    doc = {
        "id": doc_id,
        "partitionKey": partition_key,
        "quadrantType": payload.quadrantType.value,
        "title": payload.quadrantType.value,
        "blips": payload.blips.model_dump(),  # ✅ typed model → dict
        "projectName": payload.projectName,
        "projectDescription": payload.projectDescription,
        "createdBy": payload.createdBy,
        "updatedBy": updated_by,
        "point_of_contact": payload.point_of_contact or [],
        "status": Status.pending.value,
        "updatedAt": now,
    }

    # Preserve createdAt if document already exists
    try:
        existing = _container.read_item(item=doc_id, partition_key=partition_key)
        doc["createdAt"] = existing.get("createdAt", now)
    except exceptions.CosmosResourceNotFoundError:
        doc["createdAt"] = now

    saved = _container.upsert_item(doc)

    # # ✅ Index into Azure AI Search
    # try:
    #     index_blip(saved)
    # except Exception as e:
    #     print(f"⚠️ Search indexing failed (data still saved to Cosmos): {e}")

    return RadarDocOut(**saved)









# import os
#     """
#     The above function `upsert_user_profile` upserts a user profile document into Cosmos DB with fields
#     like name, age, gender, and timestamps.
#     :return: The code snippet defines a function `upsert_radar_doc` that upserts a radar blip document
#     into Cosmos DB and then returns the saved document as a `RadarDocOut` object.
#     """
# import re
# from datetime import datetime, timezone
# from typing import Any, Dict, Optional
# from dotenv import load_dotenv
# from azure.cosmos import CosmosClient, PartitionKey, exceptions
# from app.models import RadarDocIn, RadarDocOut, Status
# from app.search_repo import index_blip

# load_dotenv()

# COSMOS_ENDPOINT = os.getenv("COSMOS_ENDPOINT", "").strip()
# COSMOS_KEY = os.getenv("COSMOS_KEY", "").strip()
# COSMOS_DATABASE = os.getenv("COSMOS_DATABASE", "appdb").strip()
# COSMOS_CONTAINER = os.getenv("COSMOS_CONTAINER", "radar-blips").strip()

# if not COSMOS_ENDPOINT or not COSMOS_KEY:
#     raise RuntimeError("Missing COSMOS_ENDPOINT or COSMOS_KEY env vars")

# _client = CosmosClient(COSMOS_ENDPOINT, credential=COSMOS_KEY)
# _db = _client.create_database_if_not_exists(id=COSMOS_DATABASE)
# _container = _db.create_container_if_not_exists(
#     id=COSMOS_CONTAINER,
#     partition_key=PartitionKey(path="/partitionKey"),
# )


# def _now_iso() -> str:
#     return datetime.now(timezone.utc).isoformat()


# def _slug(text: str) -> str:
#     """Convert title to URL-safe slug for doc ID."""
#     return re.sub(r"[^a-zA-Z0-9-]", "-", text.strip().lower())


# def upsert_radar_doc(payload: RadarDocIn, updated_by: Optional[str] = None) -> RadarDocOut:
#     """Upsert a radar blip document into Cosmos DB and index into Azure AI Search."""

#     blip_title = payload.blips.get("title", payload.quadrantType.value)
#     doc_id = f"{payload.projectId}-{payload.quadrantType.value}"
#     partition_key = payload.projectId
#     now = _now_iso()

#     doc = {
#         "id": doc_id,
#         "partitionKey": partition_key,
#         "quadrantType": payload.quadrantType.value,
#         "title": payload.quadrantType.value,
#         "blips": payload.blips,
#         "projectName": payload.projectName,
#         "projectDescription": payload.projectDescription,
#         "createdBy": payload.createdBy,
#         "updatedBy": updated_by,
#         "point_of_contact": payload.point_of_contact or [],
#         "status": Status.pending.value,
#         "updatedAt": now,
#     }

#     # Preserve createdAt if already exists
#     try:
#         existing = _container.read_item(item=doc_id, partition_key=partition_key)
#         doc["createdAt"] = existing.get("createdAt", now)
#     except exceptions.CosmosResourceNotFoundError:
#         doc["createdAt"] = now

#     saved = _container.upsert_item(doc)

#     # # Index into Azure AI Search
#     # try:
#     #     index_blip(saved)
#     # except Exception as e:
#     #     print(f"⚠️ Search indexing failed (data still saved to Cosmos): {e}")

#     return RadarDocOut(**saved)










# # import os
# # from datetime import datetime, timezone
# # from typing import Any, Dict, Optional
# # from uuid import uuid4

# # from azure.cosmos import CosmosClient, PartitionKey, exceptions
# # from dotenv import load_dotenv

# # from app.models import (
# #     TechniqueBlipIn, ToolBlipIn, PlatformBlipIn, LanguageFrameworkBlipIn,
# #     TechniqueBlipOut, ToolBlipOut, PlatformBlipOut, LanguageFrameworkBlipOut,
# #     BlipType
# # )
# # from app.search_repo import index_blip  # ✅ new
# # load_dotenv()

# # COSMOS_ENDPOINT = os.getenv("COSMOS_ENDPOINT", "").strip()
# # COSMOS_KEY = os.getenv("COSMOS_KEY", "").strip()
# # COSMOS_DATABASE = os.getenv("COSMOS_DATABASE", "appdb").strip()
# # COSMOS_PARTITION_KEY = os.getenv("COSMOS_PARTITION_KEY", "/blipType").strip()

# # if not COSMOS_ENDPOINT or not COSMOS_KEY:
# #     raise RuntimeError("Missing COSMOS_ENDPOINT or COSMOS_KEY env vars")

# # _client = CosmosClient(COSMOS_ENDPOINT, credential=COSMOS_KEY)
# # _db = _client.create_database_if_not_exists(id=COSMOS_DATABASE)


# # def _get_container(container_name: str):
# #     """Get or create a container dynamically."""
# #     return _db.create_container_if_not_exists(
# #         id=container_name,
# #         partition_key=PartitionKey(path=COSMOS_PARTITION_KEY),
# #         # offer_throughput=400,
# #     )


# # def _now_iso() -> str:
# #     return datetime.now(timezone.utc).isoformat()


# # def _upsert_blip(
# #     payload: Dict[str, Any],
# #     blip_type: BlipType,
# #     blip_id: Optional[str] = None,
# # ) -> Dict[str, Any]:
# #     """
# #     Core upsert logic shared across all blip types.
# #     Each blip type gets its own Cosmos container.
# #     """
# #     container = _get_container(blip_type.value)  # e.g. "technique", "tool", etc.
# #     uid = blip_id or str(uuid4())
# #     now = _now_iso()

# #     doc = {
# #         "id": uid,
# #         "blipId": uid,
# #         "blipType": blip_type.value,
# #         **payload,
# #         "updatedAt": now,
# #     }

# #     # Preserve createdAt if document already exists
# #     try:
# #         existing = container.read_item(item=uid, partition_key=blip_type.value)
# #         doc["createdAt"] = existing.get("createdAt", now)
# #     except exceptions.CosmosResourceNotFoundError:
# #         doc["createdAt"] = now

# #     saved = container.upsert_item(doc)
    
# #     # ✅ Index into Azure AI Search after every save
# #     try:
# #         index_blip(saved)
# #     except Exception as e:
# #         print(f"⚠️ Search indexing failed (data still saved to Cosmos): {e}")
        
# #     return saved


# # # ─── Public functions per blip type ──────────────────────────────────────────

# # def upsert_technique(payload: TechniqueBlipIn, blip_id: Optional[str] = None) -> TechniqueBlipOut:
# #     data = payload.model_dump()
# #     # Serialize references to plain dicts for Cosmos
# #     data["references"] = [r.model_dump() for r in payload.references]
# #     saved = _upsert_blip(data, BlipType.technique, blip_id)
# #     return TechniqueBlipOut(**saved)


# # def upsert_tool(payload: ToolBlipIn, blip_id: Optional[str] = None) -> ToolBlipOut:
# #     data = payload.model_dump()
# #     data["references"] = [r.model_dump() for r in payload.references]
# #     print("Intool :- Data to save for tool:", data)
# #     saved = _upsert_blip(data, BlipType.tool, blip_id)
# #     return ToolBlipOut(**saved)


# # def upsert_platform(payload: PlatformBlipIn, blip_id: Optional[str] = None) -> PlatformBlipOut:
# #     data = payload.model_dump()
# #     data["references"] = [r.model_dump() for r in payload.references]
# #     saved = _upsert_blip(data, BlipType.platform, blip_id)
# #     return PlatformBlipOut(**saved)


# # def upsert_language_framework(payload: LanguageFrameworkBlipIn, blip_id: Optional[str] = None) -> LanguageFrameworkBlipOut:
# #     data = payload.model_dump()
# #     data["references"] = [r.model_dump() for r in payload.references]
# #     saved = _upsert_blip(data, BlipType.language_framework, blip_id)
# #     return LanguageFrameworkBlipOut(**saved)
























# # import os
# # from datetime import datetime, timezone
# # from typing import Any, Dict
# # from uuid import uuid4

# # from azure.cosmos import CosmosClient, PartitionKey, exceptions  # azure-cosmos
# # from dotenv import load_dotenv

# # load_dotenv()

# # COSMOS_ENDPOINT = os.getenv("COSMOS_ENDPOINT", "").strip()
# # COSMOS_KEY = os.getenv("COSMOS_KEY", "").strip()
# # COSMOS_DATABASE = os.getenv("COSMOS_DATABASE", "appdb").strip()
# # COSMOS_CONTAINER = os.getenv("COSMOS_CONTAINER", "users").strip()
# # COSMOS_PARTITION_KEY = os.getenv("COSMOS_PARTITION_KEY", "/userId").strip()

# # if not COSMOS_ENDPOINT or not COSMOS_KEY:
# #     raise RuntimeError("Missing COSMOS_ENDPOINT or COSMOS_KEY env vars")

# # _client = CosmosClient(COSMOS_ENDPOINT, credential=COSMOS_KEY)
# # _db = _client.create_database_if_not_exists(id=COSMOS_DATABASE)

# # # create container if not exists (partition key must match what you intend to use)
# # _container = _db.create_container_if_not_exists(
# #     id=COSMOS_CONTAINER,
# #     partition_key=PartitionKey(path=COSMOS_PARTITION_KEY),
# #     offer_throughput=400,  # adjust RU/s; optional
# # )

# # def _now_iso() -> str:
# #     return datetime.now(timezone.utc).isoformat()

# # def upsert_user_profile(name: str, age: int, gender: str, user_id: str | None = None) -> Dict[str, Any]:
# #     """
# #     Upserts a user profile document into Cosmos DB.
# #     Uses container.upsert_item() which replaces existing item if it already exists. :contentReference[oaicite:2]{index=2}
# #     """
# #     uid = user_id or str(uuid4())
# #     now = _now_iso()

# #     # IMPORTANT:
# #     # - Cosmos items must have an 'id' field (string)
# #     # - Your partition key field must be present (here we use userId)
# #     doc = {
# #         "id": uid,
# #         "partitionkey": uid,  # not strictly needed if partition key is /userId, but good to be explicit
# #         "userId": uid,         # keep partition key stable
# #         "name": name,
# #         "age": age,
# #         "gender": gender,
# #         "updatedAt": now,
# #     }

# #     # If it doesn't exist, set createdAt
# #     try:
# #         existing = _container.read_item(item=uid, partition_key=uid)
# #         doc["createdAt"] = existing.get("createdAt", now)
# #     except exceptions.CosmosResourceNotFoundError:
# #         doc["createdAt"] = now

# #     saved = _container.upsert_item(doc)
# #     return saved
