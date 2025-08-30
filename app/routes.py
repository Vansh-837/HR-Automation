from fastapi import APIRouter, HTTPException, Depends
import re
import json
from typing import List, Dict, Any
from fastapi.responses import JSONResponse
from app.schemas import QueryRequest, QueryResponse, ErrorResponse
from app.utils.loader import load_and_split
from app.utils.retriever import Retriever
from app.utils.generator import GeminiGenerator
from app.utils.config import Settings
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

router = APIRouter()


def get_settings():
    """Dependency to get application settings."""
    return Settings()




def get_retriever():
    """Dependency to get the document retriever instance."""
    embedder = SentenceTransformerEmbeddingFunction(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )
    retriever = Retriever(embedder=embedder)
    docs = load_and_split("data/HRpolicy.pdf")
    retriever.add_documents(docs)
    return retriever

def get_generator():
    """Dependency to get the Gemini generator instance."""
    return GeminiGenerator()

@router.post(
    "/ask",
    response_model=QueryResponse,
    responses={
        200: {"description": "Successful response"},
        400: {"model": ErrorResponse, "description": "Invalid request"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def ask_question(
    req: QueryRequest,
    retriever: Retriever = Depends(get_retriever),
    generator: GeminiGenerator = Depends(get_generator)
) -> JSONResponse:
    """
    Process a question about HR policies and return an answer with source information.
    
    Args:
        req (QueryRequest): The question request
        retriever (Retriever): Document retriever instance
        generator (GeminiGenerator): Answer generator instance
    
    Returns:
        JSONResponse: Response containing the answer and source information
    
    Raises:
        HTTPException: If there's an error processing the request
    """
    print("******************")
    # try:
    # Retrieve relevant document chunks
    chunks = retriever.retrieve(req.query)
    if not chunks:

        return JSONResponse(
            content={
                
                "success": True,
                "message": "Successfully processed query.",
                "data": {
                    "answer": "I'm sorry, I wasn't able to generate a suitable response. Could you please try rephrasing your question?",
                    "source_page": None
                }
            }
        )

    # Prepare context from chunks
    context = "\n".join([f"[Page {page}] {chunk}" for chunk, page in chunks])
    
    # Generate answer
    raw_answer = generator.generate(context, req.query)
    print("raw_answer >>>", raw_answer)
    json_string = re.sub(r"^```json|```$", "", raw_answer.strip(), flags=re.MULTILINE).strip()
    print("json_string >>>", json_string)
    
    try:
        parsed = json.loads(json_string)
        answer_text = parsed["data"].get("answer", "").strip()
        source_page = parsed["data"]["source_page"]
        

        if not answer_text or answer_text.lower() in ["n/a", "not available", "no results found"]:
            return JSONResponse(
                content={
                    "success": True,
                    "message": "Successfully processed query.",
                    "data": {
                        "answer": "I'm sorry, I wasn't able to generate a suitable response. Could you please try rephrasing your question?",
                        "source_page": None
                    }
                }
            
            )

        return JSONResponse(
            content={
                "success": True,
                "message": "Successfully processed query.",
                "data": {
                    "answer": answer_text,
                    "source_page": source_page
                }
            }
        )
    except (json.JSONDecodeError, KeyError) as e:
        print("JSON parsing failed:", e)
        status_code=500
        return JSONResponse(
            content={
                "success": False,
                "message": "Unable to interpret the answer from the model.",
                "data": {
                   
                }
            },
            
        )
            
    # except Exception as e:
    #     raise HTTPException(
    #         status_code=500,
    #         detail=f"Error processing query: {str(e)}"
    #     )

