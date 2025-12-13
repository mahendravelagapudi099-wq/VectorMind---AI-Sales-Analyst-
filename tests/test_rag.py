"""
Tests for RAG Pipeline
"""

import pytest
import pandas as pd
import numpy as np
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent))

from rag.rag_pipeline import RAGPipeline


@pytest.fixture
def sample_data():
    """Create sample sales data"""
    return pd.DataFrame({
        'date': pd.date_range('2024-01-01', periods=20),
        'product': np.random.choice(['Product A', 'Product B'], 20),
        'region': np.random.choice(['North', 'South'], 20),
        'revenue': np.random.uniform(1000, 2000, 20),
        'units': np.random.randint(10, 20, 20),
    })


def test_indexing(sample_data):
    """Test data indexing"""
    pipeline = RAGPipeline()
    count = pipeline.index_data(sample_data, clear_existing=True)
    
    assert count == len(sample_data)
    assert pipeline.get_stats()['total_documents'] == len(sample_data)


def test_query(sample_data):
    """Test querying"""
    pipeline = RAGPipeline()
    pipeline.index_data(sample_data, clear_existing=True)
    
    results = pipeline.query("What are sales for Product A?", top_k=3)
    
    assert 'question' in results
    assert 'retrieved_documents' in results
    assert len(results['retrieved_documents']) <= 3


def test_context_generation(sample_data):
    """Test context generation for LLM"""
    pipeline = RAGPipeline()
    pipeline.index_data(sample_data, clear_existing=True)
    
    context = pipeline.get_context_for_llm("Show me North region sales", top_k=5)
    
    assert isinstance(context, str)
    assert len(context) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
