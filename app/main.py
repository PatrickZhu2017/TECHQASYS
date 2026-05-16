from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.api.v1.chat import router

app = FastAPI(title="Tech QA System")

app.mount("/static", StaticFiles(directory="frontend"), name="static")

app.include_router(
    router,
    prefix="/app/v1/chat",
    tags=["chat"]
)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)