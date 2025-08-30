# rag/loader.py
from langchain_community.document_loaders import TextLoader, PyMuPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from typing import List, Optional
import os
import logging

logger = logging.getLogger(__name__)

class DocumentLoader:
    """
    A class for loading and processing documents from various file formats.
    
    Attributes:
        chunk_size (int): Size of text chunks for splitting
        chunk_overlap (int): Overlap between chunks
    """
    
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        """
        Initialize the DocumentLoader.
        
        Args:
            chunk_size (int): Size of text chunks for splitting
            chunk_overlap (int): Overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
    
    def _get_loader(self, filepath: str):
        """
        Get the appropriate document loader based on file extension.
        
        Args:
            filepath (str): Path to the document file
            
        Returns:
            DocumentLoader: Appropriate loader instance
            
        Raises:
            ValueError: If file type is not supported
        """
        ext = os.path.splitext(filepath)[-1].lower()
        
        if ext == ".txt":
            return TextLoader(filepath, encoding='utf-8')
        elif ext == ".pdf":
            return PyMuPDFLoader(filepath)
        else:
            raise ValueError(f"Unsupported file type: {ext}")
    
    def _process_metadata(self, chunks: List) -> List:
        """
        Process metadata for document chunks.
        
        Args:
            chunks (List): List of document chunks
            
        Returns:
            List: Processed chunks with updated metadata
        """
        for chunk in chunks:
            raw_page_number = chunk.metadata.get("page")
            
            if raw_page_number is not None and isinstance(raw_page_number, int):
                # PyMuPDF pages start at 0, so add 1 for 1-indexed display
                chunk.metadata["source_page"] = str(raw_page_number + 1)
            else:
                chunk.metadata["source_page"] = "unknown"
                logger.warning(
                    f"Could not determine page number for chunk. "
                    f"Raw 'page' metadata: {raw_page_number}. "
                    f"Keys in metadata: {list(chunk.metadata.keys())}"
                )
        
        return chunks
    
    def load_and_split(self, filepath: str) -> List:
        """
        Load and split a document into chunks.
        
        Args:
            filepath (str): Path to the document file
            
        Returns:
            List: List of document chunks with processed metadata
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            ValueError: If file type is not supported
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")
        
        try:
            loader = self._get_loader(filepath)
            documents = loader.load()
            logger.info(f"Loaded {len(documents)} documents from {filepath}")
            
            chunks = self.splitter.split_documents(documents)
            logger.info(f"Split into {len(chunks)} chunks")
            
            processed_chunks = self._process_metadata(chunks)
            return processed_chunks
            
        except Exception as e:
            logger.error(f"Error loading document {filepath}: {str(e)}")
            raise

# For backward compatibility
def load_and_split(filepath: str) -> List:
    """
    Legacy function to load and split documents.
    
    Args:
        filepath (str): Path to the document file
        
    Returns:
        List: List of document chunks
    """
    loader = DocumentLoader()
    return loader.load_and_split(filepath)