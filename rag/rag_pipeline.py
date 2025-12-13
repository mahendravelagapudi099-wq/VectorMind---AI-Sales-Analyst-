"""
RAG Pipeline
Complete Retrieval-Augmented Generation workflow
"""

import pandas as pd
from typing import List, Dict
import logging
from .embedder import Embedder
from .vector_store import VectorStore

logger = logging.getLogger(__name__)


class RAGPipeline:
    """End-to-end RAG pipeline for sales data"""
    
    def __init__(self, 
                 embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2",
                 persist_directory: str = "./chroma_db",
                 collection_name: str = "sales_data"):
        """
        Initialize RAG pipeline
        
        Args:
            embedding_model: Model name for embeddings
            persist_directory: ChromaDB persistence directory
            collection_name: Collection name
        """
        self.embedder = Embedder(model_name=embedding_model)
        self.vector_store = VectorStore(
            persist_directory=persist_directory,
            collection_name=collection_name
        )
        
    def index_data(self, df: pd.DataFrame, clear_existing: bool = False) -> int:
        """
        Index sales data into vector store
        
        Args:
            df: Sales DataFrame
            clear_existing: Whether to clear existing data first
            
        Returns:
            Number of documents indexed
        """
        if clear_existing:
            logger.info("Clearing existing data...")
            self.vector_store.clear()
        
        logger.info(f"Indexing {len(df)} sales records...")
        
        # Generate embeddings
        documents = self.embedder.embed_sales_data(df)
        
        # Store in vector database
        self.vector_store.add_documents(documents)
        
        logger.info(f"Successfully indexed {len(documents)} documents")
        return len(documents)
    
    def query(self, question: str, top_k: int = 5) -> Dict:
        """
        Query the RAG system
        
        Args:
            question: Natural language question
            top_k: Number of relevant documents to retrieve
            
        Returns:
            Retrieved documents and metadata
        """
        # Generate query embedding
        query_embedding = self.embedder.embed_text(question)
        
        # Search vector store
        results = self.vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k
        )
        
        return {
            'question': question,
            'retrieved_documents': results['documents'],
            'metadata': results['metadatas'],
            'relevance_scores': [1 - d for d in results['distances']],  # Convert distance to similarity
        }
    
    def get_context_for_llm(self, question: str, top_k: int = None) -> str:
        """
        Retrieve relevant context formatted for LLM
        
        Args:
            question: User question
            top_k: Number of documents to retrieve (defaults to config)
            
        Returns:
            Formatted context string
        """
        if top_k is None:
            # Lazy import to avoid circular dependency if possible, or assume global import
            import config
            top_k = config.RAG_CONFIG['top_k']
            
        results = self.query(question, top_k)
        
        context_parts = ["Here is relevant sales data:\n"]
        
        for i, (doc, metadata) in enumerate(zip(results['retrieved_documents'], results['metadata']), 1):
            context_parts.append(f"{i}. {doc}")
        
        return "\n".join(context_parts)
    
    def get_stats(self) -> Dict:
        """Get statistics about indexed data"""
        return {
            'total_documents': self.vector_store.get_count(),
            'embedding_model': self.embedder.model_name,
        }


# Example usage
if __name__ == "__main__":
    import numpy as np
    
    # Sample sales data
    sample_data = pd.DataFrame({
        'date': pd.date_range('2024-01-01', periods=20),
        'product': np.random.choice(['Product A', 'Product B', 'Product C'], 20),
        'region': np.random.choice(['North', 'South', 'East', 'West'], 20),
        'revenue': np.random.uniform(1000, 3000, 20),
        'units': np.random.randint(5, 25, 20),
    })
    
    # Initialize pipeline
    pipeline = RAGPipeline()
    
    # Index data
    pipeline.index_data(sample_data, clear_existing=True)
    
    # Query
    question = "What are the sales for Product A in the North region?"
    context = pipeline.get_context_for_llm(question, top_k=3)
    
    print(f"Question: {question}\n")
    print(f"Retrieved Context:\n{context}")
    print(f"\nStats: {pipeline.get_stats()}")
