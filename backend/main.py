from fastapi import FastAPI

app = FastAPI(title="ClaimTrace")


@app.get("/health")
def health():
    return {"status": "ok"}