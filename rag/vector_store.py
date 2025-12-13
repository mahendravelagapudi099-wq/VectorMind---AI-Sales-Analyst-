"""
Vector Store Module
ChromaDB integration for storing and retrieving embeddings
"""

import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class VectorStore:
    """Manage vector storage and retrieval using ChromaDB"""
    
    def __init__(self, persist_directory: str = "./chroma_db", collection_name: str = "sales_data"):
        """
        Initialize ChromaDB vector store
        
        Args:
            persist_directory: Directory to persist the database
            collection_name: Name of the collection
        """
        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(exist_ok=True)
        
        self.client = chromadb.PersistentClient(path=str(self.persist_directory))
        
        # Get or create collection
        try:
            self.collection = self.client.get_collection(name=collection_name)
            logger.info(f"Loaded existing collection: {collection_name}")
        except:
            self.collection = self.client.create_collection(
                name=collection_name,
                metadata={"description": "Sales data embeddings"}
            )
            logger.info(f"Created new collection: {collection_name}")
    
    def add_documents(self, documents: List[Dict]) -> None:
        """
        Add documents to the vector store
        
        Args:
            documents: List of documents with 'id', 'text', 'embedding', and 'metadata'
        """
        ids = [doc['id'] for doc in documents]
        embeddings = [doc['embedding'] for doc in documents]
        metadatas = [doc['metadata'] for doc in documents]
        documents_text = [doc['text'] for doc in documents]
        
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            metadatas=metadatas,
            documents=documents_text
        )
        
        logger.info(f"Added {len(documents)} documents to vector store")
    
    def search(self, query_embedding: List[float], top_k: int = 5) -> Dict:
        """
        Search for similar documents using vector similarity
        
        Args:
            query_embedding: Query vector
            top_k: Number of results to return
            
        Returns:
            Search results with documents, distances, and metadata
        """
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )
        
        return {
            'documents': results['documents'][0],
            'metadatas': results['metadatas'][0],
            'distances': results['distances'][0],
            'ids': results['ids'][0],
        }
    
    def search_by_metadata(self, filters: Dict, limit: int = 10) -> List[Dict]:
        """
        Search documents by metadata filters
        
        Args:
            filters: Metadata filters (e.g., {'region': 'North'})
            limit: Maximum number of results
            
        Returns:
            List of matching documents
        """
        results = self.collection.get(
            where=filters,
            limit=limit
        )
        
        return {
            'documents': results['documents'],
            'metadatas': results['metadatas'],
            'ids': results['ids'],
        }
    
    def delete_collection(self) -> None:
        """Delete the entire collection"""
        self.client.delete_collection(name=self.collection.name)
        logger.info(f"Deleted collection: {self.collection.name}")
    
    def get_count(self) -> int:
        """Get total number of documents in collection"""
        return self.collection.count()
    
    def clear(self) -> None:
        """Clear all documents from collection"""
        # Delete and recreate collection
        collection_name = self.collection.name
        self.client.delete_collection(name=collection_name)
        self.collection = self.client.create_collection(
            name=collection_name,
            metadata={"description": "Sales data embeddings"}
        )
        logger.info("Cleared all documents from collection")


# Example usage
if __name__ == "__main__":
    # Sample documents with embeddings
    sample_docs = [
        {
            'id': 'sales_1',
            'text': 'Product A sold in North region for $1500',
            'embedding': [0.1] * 384,  # Dummy embedding
            'metadata': {'product': 'Product A', 'region': 'North', 'revenue': 1500}
        },
        {
            'id': 'sales_2',
            'text': 'Product B sold in South region for $2300',
            'embedding': [0.2] * 384,
            'metadata': {'product': 'Product B', 'region': 'South', 'revenue': 2300}
        }
    ]
    
    store = VectorStore()
    store.add_documents(sample_docs)
    print(f"Total documents: {store.get_count()}")
    
    # Search
    results = store.search(query_embedding=[0.15] * 384, top_k=2)
    print(f"Search results: {len(results['documents'])} found")
