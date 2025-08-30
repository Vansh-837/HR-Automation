import os
from typing import Optional
from pydantic import  Field
from pydantic_settings import BaseSettings
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings(BaseSettings):
    """
    Application settings.
    
    Attributes:
        gemini_api_key (str): API key for Google's Gemini model
        model_name (str): Name of the Gemini model to use
        chroma_db_path (str): Path to the ChromaDB database
        collection_name (str): Name of the ChromaDB collection
        chunk_size (int): Size of text chunks for splitting
        chunk_overlap (int): Overlap between chunks
    """
    
    GEMINI_API_KEY: str = Field(..., env="GEMINI_API_KEY")
    model_name: str = Field("gemini-2.0-flash", env="MODEL_NAME")
    chroma_db_path: str = Field("./chroma_db", env="CHROMA_DB_PATH")
    collection_name: str = Field("rag_docs", env="COLLECTION_NAME")
    chunk_size: int = Field(500, env="CHUNK_SIZE")
    chunk_overlap: int = Field(50, env="CHUNK_OVERLAP")
    
    class Config:
        """Pydantic config."""
        env_file = ".env"
        case_sensitive = True

def initialize_settings() -> Settings:
    """
    Initialize application settings.
    
    Returns:
        Settings: Application settings
        
    Raises:
        ValueError: If required settings are missing
    """
    try:
        settings = Settings()
        
        # Configure Gemini
        genai.configure(api_key=settings.GEMINI_API_KEY)
        
        return settings
        
    except Exception as e:
        raise ValueError(f"Failed to initialize settings: {str(e)}")

# Initialize settings
settings = initialize_settings()

# Export settings
GEMINI_API_KEY = settings.GEMINI_API_KEY
MODEL_NAME = settings.model_name
CHROMA_DB_PATH = settings.chroma_db_path
COLLECTION_NAME = settings.collection_name
CHUNK_SIZE = settings.chunk_size
CHUNK_OVERLAP = settings.chunk_overlap  
