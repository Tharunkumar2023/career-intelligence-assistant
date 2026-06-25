from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from api import upload, chunks, embeddings, retriever, analysis, recommend, chat, security

app = FastAPI(
    title="Career Intelligence Assistant API",
    description="API for uploading resumes and job descriptions, building embeddings, retrieving matches, and generating recommendations.",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return RedirectResponse(url="/docs")


@app.get("/health")
def health():
    return {"status": "ok"}


app.include_router(upload.router, prefix="/api")
app.include_router(chunks.router, prefix="/api")
app.include_router(embeddings.router, prefix="/api")
app.include_router(retriever.router, prefix="/api")
app.include_router(analysis.router, prefix="/api")
app.include_router(recommend.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(security.router, prefix="/api")
