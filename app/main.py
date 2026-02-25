from contextlib import asynccontextmanager
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastmcp import FastMCP
from fastmcp.server.providers.openapi import RouteMap, MCPType
from fastapi import FastAPI, HTTPException, UploadFile, File
from app.document_repo import extract_blip_from_pdf
from app.models import ExtractRequest
from app.models import (
    TechniqueDocIn,
    ToolDocIn,
    PlatformDocIn,
    LanguageFrameworkDocIn,
    RadarDocOut,
    SearchRequest,
)
from app.cosmos_repo import upsert_radar_doc
from app.search_repo import search_blips

# ─── Base app ─────────────────────────────────────────────────────────────────

_base_app = FastAPI()


@_base_app.get("/hello")
def say_hello(name: str = "Guest"):
    return {"message": f"Hello {name} 👋"}


@_base_app.post("/blips/technique", response_model=RadarDocOut)
def save_technique(payload: TechniqueDocIn):
    print(f"🔥 TECHNIQUE HIT: {payload.blips.title}")
    try:
        return upsert_radar_doc(payload)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@_base_app.post("/blips/tool", response_model=RadarDocOut)
def save_tool(payload: ToolDocIn):
    print(f"🔥 TOOL HIT: {payload.blips.title}")
    try:
        return upsert_radar_doc(payload)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@_base_app.post("/blips/platform", response_model=RadarDocOut)
def save_platform(payload: PlatformDocIn):
    print(f"🔥 PLATFORM HIT: {payload.blips.title}")
    try:
        return upsert_radar_doc(payload)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@_base_app.post("/blips/language-framework", response_model=RadarDocOut)
def save_language_framework(payload: LanguageFrameworkDocIn):
    print(f"🔥 LANGUAGE/FRAMEWORK HIT: {payload.blips.title}")
    try:
        return upsert_radar_doc(payload)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@_base_app.post("/blips/search")
def search(payload: SearchRequest):
    print(f"🔍 SEARCH HIT: {payload.query}")
    try:
        return search_blips(
            query=payload.query,
            quadrant_type=payload.quadrant_type,
            top=payload.top,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# @_base_app.post("/blips/extract")
# async def extract_from_document(file: UploadFile = File(...)):
#     """
#     Accept a PDF upload, extract blip data using Document Intelligence,
#     return structured data to agent for validation before saving.
#     """
#     print(f"📄 EXTRACT HIT: {file.filename}")

#     # Validate file type
#     if not file.filename.lower().endswith(".pdf"):
#         raise HTTPException(status_code=400, detail="Only PDF files are supported.")

#     try:
#         pdf_bytes = await file.read()
#         extracted = extract_blip_from_pdf(pdf_bytes)
#         return {
#             "status": "extracted",
#             "message": "Review the extracted data. Confirm or correct before saving.",
#             "data": extracted,
#         }
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))
# # ─── MCP ──────────────────────────────────────────────────────────────────────

mcp = FastMCP.from_fastapi(
    app=_base_app,
    route_maps=[
        RouteMap(methods=["GET"], pattern=r".*\{.*\}.*", mcp_type=MCPType.RESOURCE_TEMPLATE),
        RouteMap(methods=["GET"], pattern=r".*", mcp_type=MCPType.RESOURCE),
        RouteMap(methods=["POST"], pattern=r".*", mcp_type=MCPType.TOOL),
    ],
)
mcp_app = mcp.http_app(path="/")


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with mcp_app.lifespan(app):
        yield


app = FastAPI(title="Radar Blips API", version="3.0.0", lifespan=lifespan)
app.include_router(_base_app.router)
app.mount("/mcp", mcp_app)













# from contextlib import asynccontextmanager
# from fastapi import FastAPI, HTTPException
# from app.search_repo import search_blips
# from fastmcp import FastMCP
# from fastmcp.server.providers.openapi import RouteMap, MCPType

# from app.models import (
#     TechniqueBlipIn, TechniqueBlipOut,
#     ToolBlipIn, ToolBlipOut,
#     PlatformBlipIn, PlatformBlipOut,
#     LanguageFrameworkBlipIn, LanguageFrameworkBlipOut,
#     SearchRequest
# )
# from app.cosmos_repo import (
#     upsert_technique,
#     upsert_tool,
#     upsert_platform,
#     upsert_language_framework,
# )

# # ─── Step 1: Base app with all routes ────────────────────────────────────────

# _base_app = FastAPI()


# @_base_app.get("/hello")
# def say_hello(name: str = "Guest"):
#     return {"message": f"Hello {name} 👋"}


# @_base_app.post("/blips/technique", response_model=TechniqueBlipOut)
# def save_technique(payload: TechniqueBlipIn):
#     print("🔥 TECHNIQUE HIT")
#     try:
#         return upsert_technique(payload)
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))


# @_base_app.post("/blips/tool", response_model=ToolBlipOut)
# def save_tool(payload: ToolBlipIn):
#     print("🔥 TOOL HIT",payload)
#     try:
#         return upsert_tool(payload)
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))


# @_base_app.post("/blips/platform", response_model=PlatformBlipOut)
# def save_platform(payload: PlatformBlipIn):
#     print("🔥 PLATFORM HIT")
#     try:
#         return upsert_platform(payload)
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))


# @_base_app.post("/blips/language-framework", response_model=LanguageFrameworkBlipOut)
# def save_language_framework(payload: LanguageFrameworkBlipIn):
#     print("🔥 LANGUAGE/FRAMEWORK HIT")
#     try:
#         return upsert_language_framework(payload)
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# # ✅ New search endpoint — MCP agent can use this to find blips
# # ✅ Change to POST so it gets mapped as TOOL
# @_base_app.post("/blips/search")
# def search(payload: SearchRequest, top: int = 5):
#     print(f"🔍 SEARCH HIT: {payload.query}")
#     try:
#         return search_blips(query=payload.query, blip_type=payload.blip_type, top=top)
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# # ─── Step 2: MCP from base app ───────────────────────────────────────────────

# mcp = FastMCP.from_fastapi(
#     app=_base_app,
#     route_maps=[
#         RouteMap(methods=["GET"], pattern=r".*\{.*\}.*", mcp_type=MCPType.RESOURCE_TEMPLATE),
#         RouteMap(methods=["GET"], pattern=r".*", mcp_type=MCPType.RESOURCE),
#         RouteMap(methods=["POST"], pattern=r".*", mcp_type=MCPType.TOOL),
#     ],
# )
# mcp_app = mcp.http_app(path="/")


# # ─── Step 3: Real app with lifespan ──────────────────────────────────────────

# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     async with mcp_app.lifespan(app):
#         yield

# app = FastAPI(title="Radar Blips API", version="2.0.0", lifespan=lifespan)

# # ─── Step 4: Re-register routes ──────────────────────────────────────────────

# app.include_router(_base_app.router)

# # ─── Step 5: Mount MCP ───────────────────────────────────────────────────────

# app.mount("/mcp", mcp_app)











# # from contextlib import asynccontextmanager
# # from fastapi import FastAPI, HTTPException
# # from fastmcp import FastMCP
# # from fastmcp.server.providers.openapi import RouteMap, MCPType
# # from app.models import UserProfileIn, UserProfileOut
# # from app.cosmos_repo import upsert_user_profile

# # # Step 1: Create FastAPI WITHOUT MCP first
# # _base_app = FastAPI()

# # @_base_app.post("/save-profile", response_model=UserProfileOut)
# # def save_profile(payload: UserProfileIn):
# #     print("🔥 SAVE PROFILE HIT")
# #     try:
# #         saved = upsert_user_profile(
# #             name=payload.name,
# #             age=payload.age,
# #             gender=payload.gender.value,
# #         )
# #         return saved
# #     except Exception as e:
# #         raise HTTPException(status_code=500, detail=str(e))

# # @_base_app.get("/hello")
# # def say_hello(name: str = "Guest"):
# #     return {"message": f"Hello {name} 👋"}

# # # Step 2: Create MCP from that base app
# # mcp = FastMCP.from_fastapi(
# #     app=_base_app,
# #     route_maps=[
# #         RouteMap(methods=["GET"], pattern=r".*\{.*\}.*", mcp_type=MCPType.RESOURCE_TEMPLATE),
# #         RouteMap(methods=["GET"], pattern=r".*", mcp_type=MCPType.RESOURCE),
# #         RouteMap(methods=["POST"], pattern=r".*", mcp_type=MCPType.TOOL),
# #     ],
# # )
# # mcp_app = mcp.http_app(path="/")

# # # Step 3: Create the REAL app with lifespan
# # @asynccontextmanager
# # async def lifespan(app: FastAPI):
# #     async with mcp_app.lifespan(app):
# #         yield

# # app = FastAPI(title="Sample FastAPI App", version="1.0.0", lifespan=lifespan)

# # # Step 4: Re-register routes on real app
# # app.include_router(_base_app.router)

# # # Step 5: Mount MCP
# # app.mount("/mcp", mcp_app)