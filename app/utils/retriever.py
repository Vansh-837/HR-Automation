from chromadb import PersistentClient
from spellchecker import SpellChecker
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
from typing import List, Tuple, Optional, Dict, Any
import os
import logging

logger = logging.getLogger(__name__)

class Retriever:
    """
    A class for retrieving relevant document chunks using ChromaDB.
    
    Attributes:
        client (PersistentClient): ChromaDB client instance
        collection: ChromaDB collection for document storage
    """
    
    def __init__(
        self,
        embedder: Optional[SentenceTransformerEmbeddingFunction] = None,
        collection_name: str = "rag_docs",
        db_path: str = "./chroma_db"
    ):
        """
        Initialize the Retriever.
        
        Args:
            embedder: Embedding function for document vectors
            collection_name (str): Name of the ChromaDB collection
            db_path (str): Path to the ChromaDB database
        """
        logger.info(f"Initializing ChromaDB client at '{db_path}'...")
        self.client = PersistentClient(path=db_path)
        
        existing_collections = [col.name for col in self.client.list_collections()]
        if collection_name in existing_collections:
            logger.info(f"Using existing collection: '{collection_name}'")
        else:
            logger.info(f"Creating new collection: '{collection_name}'")
        
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=embedder
        )
    
    def add_documents(self, docs: List[Any]) -> None:
        """
        Add documents to the collection.
        
        Args:
            docs (List[Any]): List of documents to add
            
        Raises:
            ValueError: If documents list is empty
        """
        if not docs:
            raise ValueError("No documents provided")
        
        if self.collection.count() > 0:
            logger.info("Collection already contains embeddings. Skipping addition.")
            return
        
        logger.info(f"Adding {len(docs)} documents to the collection...")
        
        try:
            texts = [doc.page_content for doc in docs]
            metadatas = []
            
            for doc in docs:
                page = doc.metadata.get("source_page") or doc.metadata.get("page") or "unknown"
                metadatas.append({
                    "page": str(page),
                    "source": doc.metadata.get("source", "")
                })
            
            self.collection.add(
                documents=texts,
                metadatas=metadatas,
                ids=[f"doc_{i}" for i in range(len(texts))]
            )
            
            logger.info("Document embeddings added successfully.")
            
        except Exception as e:
            logger.error(f"Error adding documents: {str(e)}")
            raise
    
    def retrieve(
        self,
        query: str,
        k: int = 3
) ->    List[Tuple[str, str]]:
        """
        Retrieve relevant document chunks for a query.
        """
        if not query.strip():
            raise ValueError("Query cannot be empty")

        logger.info(f"Original query: '{query}'")

        # Spell correction
        spell = SpellChecker()
        corrected_query = " ".join([
            word if word in spell else (spell.correction(word) or word)
            for word in query.split()
        ])
        
        logger.info(f"Corrected query: '{corrected_query}'")

        try:
            results = self.collection.query(
                query_texts=[corrected_query],
                n_results=k,
                include=["documents", "metadatas"]
            )

            logger.info("Retrieval complete.")

            return [
                (doc, metadata.get("page", "unknown"))
                for doc, metadata in zip(results["documents"][0], results["metadatas"][0])
            ]

        except Exception as e:
            logger.error(f"Error retrieving documents: {str(e)}")
            raise