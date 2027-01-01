from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from admin import router as admin_router
from articles import router as articles_router
from auth import router as auth_router
from claims import router as claims_router
from dashboard import router as dashboard_router
from reports import evidence_router, reports_router
from user_profile import router as profile_router

app = FastAPI(title="ClaimTrace")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

for router in [auth_router, profile_router, admin_router, articles_router,
               claims_router, reports_router, evidence_router, dashboard_router]:
    app.include_router(router)


@app.get("/health")
def health():
    return {"status": "ok"}