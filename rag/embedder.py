"""
Embedder Module
Generate embeddings for sales data using sentence-transformers
"""

from sentence_transformers import SentenceTransformer
import pandas as pd
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


class Embedder:
    """Generate embeddings for text documents"""
    
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        """
        Initialize embedder with specified model
        
        Args:
            model_name: HuggingFace model name for embeddings
        """
        logger.info(f"Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
        self.model_name = model_name
        
    def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for a single text
        
        Args:
            text: Input text
            
        Returns:
            Embedding vector as list of floats
        """
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding.tolist()
    
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts
        
        Args:
            texts: List of input texts
            
        Returns:
            List of embedding vectors
        """
        embeddings = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=True)
        return embeddings.tolist()
    
    def sales_row_to_text(self, row: Dict) -> str:
        """
        Convert a sales data row to descriptive text
        
        Args:
            row: Dictionary representing a sales record
            
        Returns:
            Formatted text description
        """
        parts = []
        
        if 'date' in row:
            parts.append(f"Date: {row['date']}")
        if 'product' in row:
            parts.append(f"Product: {row['product']}")
        if 'region' in row:
            parts.append(f"Region: {row['region']}")
        if 'revenue' in row:
            parts.append(f"Revenue: ${row['revenue']:.2f}")
        if 'units' in row:
            parts.append(f"Units sold: {row['units']}")
        
        return ". ".join(parts)
    
    def embed_sales_data(self, df: pd.DataFrame) -> List[Dict]:
        """
        Convert sales DataFrame to documents with embeddings
        
        Args:
            df: Sales DataFrame
            
        Returns:
            List of documents with text, metadata, and embeddings
        """
        documents = []
        
        for idx, row in df.iterrows():
            text = self.sales_row_to_text(row.to_dict())
            
            doc = {
                'id': f"sales_{idx}",
                'text': text,
                'metadata': {
                    'date': str(row.get('date', '')),
                    'product': str(row.get('product', '')),
                    'region': str(row.get('region', '')),
                    'revenue': float(row.get('revenue', 0)),
                    'units': int(row.get('units', 0)),
                }
            }
            
            documents.append(doc)
        
        # Generate embeddings in batch
        texts = [doc['text'] for doc in documents]
        embeddings = self.embed_batch(texts)
        
        # Add embeddings to documents
        for doc, embedding in zip(documents, embeddings):
            doc['embedding'] = embedding
        
        logger.info(f"Generated embeddings for {len(documents)} sales records")
        
        return documents


# Example usage
if __name__ == "__main__":
    import numpy as np
    
    # Sample data
    sample_data = pd.DataFrame({
        'date': pd.date_range('2024-01-01', periods=5),
        'product': ['Product A', 'Product B', 'Product A', 'Product C', 'Product B'],
        'region': ['North', 'South', 'East', 'West', 'North'],
        'revenue': [1500, 2300, 1800, 2100, 1900],
        'units': [10, 15, 12, 14, 13],
    })
    
    embedder = Embedder()
    documents = embedder.embed_sales_data(sample_data)
    
    print(f"Generated {len(documents)} documents")
    print(f"Sample document: {documents[0]['text']}")
    print(f"Embedding dimension: {len(documents[0]['embedding'])}")
