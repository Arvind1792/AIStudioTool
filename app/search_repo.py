import os
from typing import Optional
from dotenv import load_dotenv
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex, SearchField, SearchFieldDataType,
    SimpleField, SearchableField, VectorSearch,
    HnswAlgorithmConfiguration, VectorSearchProfile,
    SemanticConfiguration, SemanticSearch,
    SemanticPrioritizedFields, SemanticField,
    ComplexField,
)
from azure.search.documents.models import VectorizedQuery
from azure.core.credentials import AzureKeyCredential
from openai import AzureOpenAI

load_dotenv()

SEARCH_ENDPOINT = os.getenv("SEARCH_ENDPOINT", "").strip()
SEARCH_KEY = os.getenv("SEARCH_KEY", "").strip()
SEARCH_INDEX = os.getenv("SEARCH_INDEX", "radar-blips").strip()
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY", "").strip()
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT", "").strip()
AZURE_OPENAI_EMBEDDING_DEPLOYMENT = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-large").strip()
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-05-01-preview").strip()

if not SEARCH_ENDPOINT or not SEARCH_KEY:
    raise RuntimeError("Missing SEARCH_ENDPOINT or SEARCH_KEY env vars")

_credential = AzureKeyCredential(SEARCH_KEY)
_search_client = SearchClient(endpoint=SEARCH_ENDPOINT, index_name=SEARCH_INDEX, credential=_credential)
_index_client = SearchIndexClient(endpoint=SEARCH_ENDPOINT, credential=_credential)
_openai_client = AzureOpenAI(
    api_key=AZURE_OPENAI_API_KEY,
    azure_endpoint=AZURE_OPENAI_ENDPOINT,
    api_version=AZURE_OPENAI_API_VERSION,
)


def _ensure_index():
    existing = [idx.name for idx in _index_client.list_indexes()]
    if SEARCH_INDEX in existing:
        return

    fields = [
        # ─── Top-level fields ──────────────────────────────────────────
        SimpleField(name="id", type=SearchFieldDataType.String, key=True, filterable=True),
        SimpleField(name="partitionKey", type=SearchFieldDataType.String, filterable=True),
        SimpleField(name="quadrantType", type=SearchFieldDataType.String, filterable=True, facetable=True),
        SearchableField(name="title", type=SearchFieldDataType.String),
        SimpleField(name="projectName", type=SearchFieldDataType.String, filterable=True),
        SimpleField(name="projectDescription", type=SearchFieldDataType.String),
        SimpleField(name="status", type=SearchFieldDataType.String, filterable=True, facetable=True),
        SimpleField(name="createdBy", type=SearchFieldDataType.String, filterable=True),
        SimpleField(
            name="createdAt",
            type=SearchFieldDataType.DateTimeOffset,
            filterable=True,
            sortable=True,
        ),
        SimpleField(
            name="updatedAt",
            type=SearchFieldDataType.DateTimeOffset,
            filterable=True,
            sortable=True,
        ),
        SimpleField(
            name="point_of_contact",
            type=SearchFieldDataType.Collection(SearchFieldDataType.String),
            filterable=True,
        ),

        # ─── blips ComplexType ─────────────────────────────────────────
        ComplexField(name="blips", fields=[
            SearchableField(name="title", type=SearchFieldDataType.String),
            SimpleField(name="ring", type=SearchFieldDataType.String, filterable=True, facetable=True),

            # Languages & Frameworks
            SearchableField(name="languageOverview", type=SearchFieldDataType.String),
            SearchableField(name="runtimeAndExecutionModel", type=SearchFieldDataType.String),
            SearchField(
                name="keyFeatures",
                type=SearchFieldDataType.Collection(SearchFieldDataType.String),
                searchable=True,
            ),
            SearchableField(name="ecosystemAndTooling", type=SearchFieldDataType.String),
            SearchableField(name="backwardCompatibility", type=SearchFieldDataType.String),
            SearchableField(name="migrationGuidance", type=SearchFieldDataType.String),
            SearchField(
                name="knownChallenges",
                type=SearchFieldDataType.Collection(SearchFieldDataType.String),
                searchable=True,
            ),

            # Techniques
            SearchableField(name="overview", type=SearchFieldDataType.String),
            SearchableField(name="detailedDescription", type=SearchFieldDataType.String),
            SearchableField(name="architecturalGuidelines", type=SearchFieldDataType.String),
            SearchableField(name="benefits", type=SearchFieldDataType.String),
            SearchableField(name="tradeOffsAndRisks", type=SearchFieldDataType.String),
            SearchableField(name="implementationConsiderations", type=SearchFieldDataType.String),
            SearchableField(name="antiPatterns", type=SearchFieldDataType.String),

            # Tools
            SearchableField(name="productOverview", type=SearchFieldDataType.String),
            SearchableField(name="technicalCapabilities", type=SearchFieldDataType.String),
            SearchableField(name="architectureNotes", type=SearchFieldDataType.String),
            SearchableField(name="modelSupportDetails", type=SearchFieldDataType.String),
            SearchableField(name="integrationDetails", type=SearchFieldDataType.String),
            SearchableField(name="securityAndCompliance", type=SearchFieldDataType.String),
            SearchableField(name="operationalConsiderations", type=SearchFieldDataType.String),
            SearchableField(name="knownLimitations", type=SearchFieldDataType.String),
            SearchableField(name="alternativesAndComparison", type=SearchFieldDataType.String),

            # Platforms
            SearchableField(name="platformOverview", type=SearchFieldDataType.String),
            SearchableField(name="architectureAndComponents", type=SearchFieldDataType.String),
            SearchableField(name="scalabilityAndAvailability", type=SearchFieldDataType.String),
            SearchableField(name="securityModel", type=SearchFieldDataType.String),
            SearchableField(name="costModelDetails", type=SearchFieldDataType.String),
            SearchableField(name="operationalComplexity", type=SearchFieldDataType.String),
            SearchableField(name="complianceAndCertifications", type=SearchFieldDataType.String),
            SearchableField(name="vendorLockInAssessment", type=SearchFieldDataType.String),

            # Shared
            SearchField(
                name="references",
                type=SearchFieldDataType.Collection(SearchFieldDataType.String),
                searchable=True,
            ),
        ]),

        # ─── Vector field ──────────────────────────────────────────────
        SearchField(
            name="contentVector",
            type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
            searchable=True,
            vector_search_dimensions=3072,  # text-embedding-3-large
            vector_search_profile_name="radar-vector-profile",
        ),
    ]

    vector_search = VectorSearch(
        algorithms=[HnswAlgorithmConfiguration(name="radar-hnsw")],
        profiles=[VectorSearchProfile(
            name="radar-vector-profile",
            algorithm_configuration_name="radar-hnsw"
        )],
    )

    semantic_config = SemanticConfiguration(
        name="radar-semantic-config",
        prioritized_fields=SemanticPrioritizedFields(
            title_field=SemanticField(field_name="title"),
            content_fields=[
                SemanticField(field_name="projectName"),
                SemanticField(field_name="projectDescription"),
            ],
        ),
    )

    _index_client.create_index(SearchIndex(
        name=SEARCH_INDEX,
        fields=fields,
        vector_search=vector_search,
        semantic_search=SemanticSearch(configurations=[semantic_config]),
    ))
    print(f"✅ Search index '{SEARCH_INDEX}' created.")


def _get_embedding(text: str) -> list[float]:
    response = _openai_client.embeddings.create(
        input=text,
        model=AZURE_OPENAI_EMBEDDING_DEPLOYMENT,
    )
    return response.data[0].embedding


def _build_embed_text(doc: dict) -> str:
    """Build text to embed from all meaningful fields."""
    blips = doc.get("blips", {})

    # Collect all text fields
    fields = [
        doc.get("projectName", ""),
        doc.get("quadrantType", ""),
        blips.get("title", ""),
        blips.get("languageOverview", ""),
        blips.get("overview", ""),
        blips.get("productOverview", ""),
        blips.get("platformOverview", ""),
        blips.get("technicalCapabilities", ""),
        blips.get("ecosystemAndTooling", ""),
        blips.get("benefits", ""),
        blips.get("tradeOffsAndRisks", ""),
        blips.get("knownLimitations", ""),
        blips.get("alternativesAndComparison", ""),
        blips.get("alternatives", ""),
        blips.get("integrationDetails", ""),
        " ".join(blips.get("keyFeatures", []) or []),
        " ".join(blips.get("knownChallenges", []) or []),
    ]

    return " ".join(filter(None, fields))


def _normalize_for_index(doc: dict) -> dict:
    """
    Map Cosmos doc directly to search index schema.
    blips stays nested as ComplexType.
    """
    blips = doc.get("blips", {})

    # Ensure keyFeatures and knownChallenges are lists
    if isinstance(blips.get("keyFeatures"), str):
        blips["keyFeatures"] = [blips["keyFeatures"]]
    if isinstance(blips.get("knownChallenges"), str):
        blips["knownChallenges"] = [blips["knownChallenges"]]

    return {
        "id": doc["id"],
        "partitionKey": doc.get("partitionKey", ""),
        "quadrantType": doc.get("quadrantType", ""),
        "title": doc.get("title", ""),
        "projectName": doc.get("projectName", ""),
        "projectDescription": doc.get("projectDescription", ""),
        "status": doc.get("status", "pending"),
        "createdBy": doc.get("createdBy", ""),
        "createdAt": doc.get("createdAt", ""),
        "updatedAt": doc.get("updatedAt", ""),
        "point_of_contact": doc.get("point_of_contact", []),
        "blips": blips,
        "contentVector": _get_embedding(_build_embed_text(doc)),
    }


def index_blip(doc: dict) -> None:
    _ensure_index()
    search_doc = _normalize_for_index(doc)
    _search_client.upload_documents(documents=[search_doc])
    print(f"🔍 Indexed '{doc.get('blips', {}).get('title', doc.get('id'))}' into Azure AI Search.")


def search_blips(query: str, quadrant_type: Optional[str] = None, top: int = 5) -> list[dict]:
    _ensure_index()

    vector_query = VectorizedQuery(
        vector=_get_embedding(query),
        k_nearest_neighbors=top,
        fields="contentVector",
    )

    results = _search_client.search(
        search_text=query,
        vector_queries=[vector_query],
        filter=f"quadrantType eq '{quadrant_type}'" if quadrant_type else None,
        # ✅ removed query_type="semantic" and semantic_configuration_name
        top=top,
        select=[
            "id", "partitionKey", "quadrantType", "title",
            "projectName", "status", "createdBy", "createdAt",
            "blips/title", "blips/ring",
            "blips/productOverview",
            "blips/languageOverview",
            "blips/overview",
            "blips/platformOverview",
        ],
    )

    return [
        {k: v for k, v in result.items() if not k.startswith("@")}
        for result in results
    ]
# ```

# **Option 2 — Enable semantic search on your existing index via Azure Portal (if you want it):**
# ```
# portal.azure.com
# → Open your Azure AI Search resource
# → Left sidebar: "Indexes" → click "radar-blips"
# → Click "Semantic configurations" tab
# → Click "Add semantic configuration"
# → Name: "radar-semantic-config"
# → Title field: "title"
# → Content fields: add "projectName", "projectDescription"
# → Save












# import os
# from typing import Optional
# from dotenv import load_dotenv
# from azure.search.documents import SearchClient
# from azure.search.documents.indexes import SearchIndexClient
# from azure.search.documents.indexes.models import (
#     SearchIndex, SearchField, SearchFieldDataType,
#     SimpleField, SearchableField, VectorSearch,
#     HnswAlgorithmConfiguration, VectorSearchProfile,
#     SemanticConfiguration, SemanticSearch, SemanticPrioritizedFields,
#     SemanticField
# )
# from azure.search.documents.models import VectorizedQuery
# from azure.core.credentials import AzureKeyCredential
# from openai import AzureOpenAI

# load_dotenv()

# # ─── Config ───────────────────────────────────────────────────────────────────

# SEARCH_ENDPOINT = os.getenv("SEARCH_ENDPOINT", "").strip()
# SEARCH_KEY = os.getenv("SEARCH_KEY", "").strip()
# SEARCH_INDEX = os.getenv("SEARCH_INDEX", "radar-blips").strip()

# AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY", "").strip()
# AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT", "").strip()
# AZURE_OPENAI_EMBEDDING_DEPLOYMENT = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-small").strip()
# AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-05-01-preview").strip()

# if not SEARCH_ENDPOINT or not SEARCH_KEY:
#     raise RuntimeError("Missing SEARCH_ENDPOINT or SEARCH_KEY env vars")

# if not AZURE_OPENAI_API_KEY or not AZURE_OPENAI_ENDPOINT:
#     raise RuntimeError("Missing AZURE_OPENAI_API_KEY or AZURE_OPENAI_ENDPOINT env vars")

# # ─── Clients ──────────────────────────────────────────────────────────────────

# _credential = AzureKeyCredential(SEARCH_KEY)

# _search_client = SearchClient(
#     endpoint=SEARCH_ENDPOINT,
#     index_name=SEARCH_INDEX,
#     credential=_credential,
# )

# _index_client = SearchIndexClient(
#     endpoint=SEARCH_ENDPOINT,
#     credential=_credential,
# )

# # ✅ Azure AI Foundry uses AzureOpenAI client
# _openai_client = AzureOpenAI(
#     api_key=AZURE_OPENAI_API_KEY,
#     azure_endpoint=AZURE_OPENAI_ENDPOINT,
#     api_version=AZURE_OPENAI_API_VERSION,
# )


# # ─── Index setup ──────────────────────────────────────────────────────────────

# def _ensure_index():
#     """Create the search index with vector + semantic support if not exists."""
#     existing = [idx.name for idx in _index_client.list_indexes()]
#     if SEARCH_INDEX in existing:
#         return

#     fields = [
#         SimpleField(name="id", type=SearchFieldDataType.String, key=True, filterable=True),
#         SimpleField(name="blipId", type=SearchFieldDataType.String, filterable=True),
#         SimpleField(name="blipType", type=SearchFieldDataType.String, filterable=True, facetable=True),
#         SearchableField(name="title", type=SearchFieldDataType.String),
#         SearchableField(name="overview", type=SearchFieldDataType.String),
#         SearchableField(name="strengths", type=SearchFieldDataType.String),
#         SearchableField(name="limitations", type=SearchFieldDataType.String),
#         SearchableField(name="useCases", type=SearchFieldDataType.String),
#         SearchableField(name="securityNotes", type=SearchFieldDataType.String),
#         SearchableField(name="operationalConsiderations", type=SearchFieldDataType.String),
#         SearchableField(name="alternatives", type=SearchFieldDataType.String),
#         SimpleField(name="createdAt", type=SearchFieldDataType.String, filterable=True, sortable=True),
#         SearchField(
#             name="contentVector",
#             type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
#             searchable=True,
#             vector_search_dimensions=1536,
#             vector_search_profile_name="radar-vector-profile",
#         ),
#     ]

#     vector_search = VectorSearch(
#         algorithms=[HnswAlgorithmConfiguration(name="radar-hnsw")],
#         profiles=[VectorSearchProfile(
#             name="radar-vector-profile",
#             algorithm_configuration_name="radar-hnsw"
#         )],
#     )

#     semantic_config = SemanticConfiguration(
#         name="radar-semantic-config",
#         prioritized_fields=SemanticPrioritizedFields(
#             title_field=SemanticField(field_name="title"),
#             content_fields=[
#                 SemanticField(field_name="overview"),
#                 SemanticField(field_name="useCases"),
#                 SemanticField(field_name="strengths"),
#                 SemanticField(field_name="limitations"),
#             ],
#         ),
#     )

#     index = SearchIndex(
#         name=SEARCH_INDEX,
#         fields=fields,
#         vector_search=vector_search,
#         semantic_search=SemanticSearch(configurations=[semantic_config]),
#     )

#     _index_client.create_index(index)
#     print(f"✅ Search index '{SEARCH_INDEX}' created.")


# # ─── Embedding ────────────────────────────────────────────────────────────────

# def _get_embedding(text: str) -> list[float]:
#     """Generate vector embedding via Azure AI Foundry deployment."""
#     response = _openai_client.embeddings.create(
#         input=text,
#         model=AZURE_OPENAI_EMBEDDING_DEPLOYMENT,  # deployment name
#     )
#     return response.data[0].embedding


# # ─── Normalize blip → flat search doc ────────────────────────────────────────

# def _normalize_for_index(blip: dict) -> dict:
#     """Flatten type-specific fields into common search schema."""

#     overview = (
#         blip.get("techniqueOverview") or
#         blip.get("productOverview") or
#         blip.get("platformOverview") or
#         blip.get("languageOverview") or ""
#     )

#     security = (
#         blip.get("securityImplications") or
#         blip.get("securityAndCompliance") or
#         blip.get("securityModel") or
#         blip.get("securityConsiderations") or ""
#     )

#     alternatives = (
#         blip.get("alternativesAndComparison") or
#         blip.get("alternatives") or ""
#     )

#     embed_text = " ".join(filter(None, [
#         blip.get("title", ""),
#         overview,
#         blip.get("useCases", ""),
#         blip.get("strengths", ""),
#         blip.get("limitations", "") or blip.get("knownLimitations", ""),
#         blip.get("keyFeatures", ""),
#         blip.get("technicalCapabilities", ""),
#     ]))

#     return {
#         "id": blip["blipId"],
#         "blipId": blip["blipId"],
#         "blipType": blip.get("blipType", ""),
#         "title": blip.get("title", ""),
#         "overview": overview,
#         "strengths": blip.get("strengths", ""),
#         "limitations": blip.get("limitations") or blip.get("knownLimitations", ""),
#         "useCases": blip.get("useCases", ""),
#         "securityNotes": security,
#         "operationalConsiderations": blip.get("operationalConsiderations", ""),
#         "alternatives": alternatives,
#         "createdAt": blip.get("createdAt", ""),
#         "contentVector": _get_embedding(embed_text),
#     }


# # ─── Public functions ─────────────────────────────────────────────────────────

# def index_blip(blip: dict) -> None:
#     """Index blip into Azure AI Search after Cosmos DB save."""
#     _ensure_index()
#     doc = _normalize_for_index(blip)
#     _search_client.upload_documents(documents=[doc])
#     print(f"🔍 Indexed blip '{blip.get('title')}' into Azure AI Search.")


# def search_blips(query: str, blip_type: Optional[str] = None, top: int = 5) -> list[dict]:
#     """Hybrid search — full-text + vector + semantic."""
#     _ensure_index()

#     query_vector = _get_embedding(query)

#     vector_query = VectorizedQuery(
#         vector=query_vector,
#         k_nearest_neighbors=top,
#         fields="contentVector",
#     )

#     results = _search_client.search(
#         search_text=query,
#         vector_queries=[vector_query],
#         filter=f"blipType eq '{blip_type}'" if blip_type else None,
#         query_type="semantic",
#         semantic_configuration_name="radar-semantic-config",
#         top=top,
#         select=[
#             "blipId", "blipType", "title", "overview",
#             "useCases", "strengths", "limitations"
#         ],
#     )

#     return [
#         {k: v for k, v in result.items() if not k.startswith("@")}
#         for result in results
#     ]