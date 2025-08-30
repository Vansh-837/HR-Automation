from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from app.routes import router
from app.utils.config import Settings
from fastapi.responses import JSONResponse


# Load settings
settings = Settings()


print("Gemini API Key >>>", settings.GEMINI_API_KEY)
# Initialize FastAPI application
app = FastAPI(
    title="HR Policy QA with Gemini + RAG",
    description="A question-answering system for HR policies using Gemini and RAG",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": str(exc.detail),
            "data": {}
        }
    )

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(router, prefix="")