# from fastapi import FastAPI, HTTPException
# from fastmcp import FastMCP
# from fastmcp.server.providers.openapi import RouteMap, MCPType
# from app.models import UserProfileIn, UserProfileOut
# from app.cosmos_repo import upsert_user_profile

# # ✅ Create FastAPI app
# app = FastAPI(title="Sample FastAPI App", version="1.0.0")

# @app.post("/save-profile", response_model=UserProfileOut)
# def save_profile(payload: UserProfileIn):
#     print("🔥 SAVE PROFILE HIT")
#     try:
#         saved = upsert_user_profile(
#             name=payload.name,
#             age=payload.age,
#             gender=payload.gender.value,
#         )
#         return saved
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# @app.get("/hello")
# def say_hello(name: str = "Guest"):
#     return {"message": f"Hello {name} 👋"}

# # ✅ Create MCP from FastAPI
# mcp = FastMCP.from_fastapi(
#     app=app,
#     route_maps=[
#         RouteMap(methods=["GET"], pattern=r".*\{.*\}.*", mcp_type=MCPType.RESOURCE_TEMPLATE),
#         RouteMap(methods=["GET"], pattern=r".*", mcp_type=MCPType.RESOURCE),
#     ],
# )
# # print([x for x in dir(mcp) if not x.startswith('_')])
# # ✅ v2.x — mount the ASGI app correctly
# app.mount("/mcp", mcp.http_app(path="/"))  # try this first
# # If that fails, try: app.mount("/mcp", mcp.asgi_app)


from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastmcp import FastMCP
from fastmcp.server.providers.openapi import RouteMap, MCPType
from app.models import UserProfileIn, UserProfileOut
from app.cosmos_repo import upsert_user_profile

# Step 1: Create FastAPI WITHOUT MCP first
_base_app = FastAPI()

@_base_app.post("/save-profile", response_model=UserProfileOut)
def save_profile(payload: UserProfileIn):
    print("🔥 SAVE PROFILE HIT")
    try:
        saved = upsert_user_profile(
            name=payload.name,
            age=payload.age,
            gender=payload.gender.value,
        )
        return saved
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@_base_app.get("/hello")
def say_hello(name: str = "Guest"):
    return {"message": f"Hello {name} 👋"}

# Step 2: Create MCP from that base app
mcp = FastMCP.from_fastapi(
    app=_base_app,
    route_maps=[
        RouteMap(methods=["GET"], pattern=r".*\{.*\}.*", mcp_type=MCPType.RESOURCE_TEMPLATE),
        RouteMap(methods=["GET"], pattern=r".*", mcp_type=MCPType.RESOURCE),
        RouteMap(methods=["POST"], pattern=r".*", mcp_type=MCPType.TOOL),
    ],
)
mcp_app = mcp.http_app(path="/")

# Step 3: Create the REAL app with lifespan
@asynccontextmanager
async def lifespan(app: FastAPI):
    async with mcp_app.lifespan(app):
        yield

app = FastAPI(title="Sample FastAPI App", version="1.0.0", lifespan=lifespan)

# Step 4: Re-register routes on real app
app.include_router(_base_app.router)

# Step 5: Mount MCP
app.mount("/mcp", mcp_app)