from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from admin import router as admin_router
from articles import router as articles_router
from auth import router as auth_router
from claims import router as claims_router
from user_profile import router as profile_router

app = FastAPI(title="ClaimTrace")

# React frontend ko backend se baat karne ki ijazat
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(profile_router)
app.include_router(admin_router)
app.include_router(articles_router)
app.include_router(claims_router)


@app.get("/health")
def health():
    return {"status": "ok"}