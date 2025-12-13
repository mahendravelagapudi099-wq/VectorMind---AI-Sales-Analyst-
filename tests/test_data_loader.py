"""
Tests for Data Loader
"""

import pytest
import pandas as pd
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent))

from data.data_loader import DataLoader


def test_load_csv():
    """Test loading CSV file"""
    loader = DataLoader()
    df = loader.load("data/sample_sales.csv")
    
    assert df is not None
    assert len(df) > 0
    assert 'date' in df.columns
    assert 'revenue' in df.columns


def test_normalization():
    """Test data normalization"""
    loader = DataLoader()
    df = loader.load("data/sample_sales.csv")
    
    # Check data types
    assert pd.api.types.is_datetime64_any_dtype(df['date'])
    assert pd.api.types.is_numeric_dtype(df['revenue'])
    assert pd.api.types.is_integer_dtype(df['units'])


def test_summary():
    """Test summary statistics"""
    loader = DataLoader()
    df = loader.load("data/sample_sales.csv")
    summary = loader.get_summary()
    
    assert 'total_records' in summary
    assert summary['total_records'] > 0
    assert 'total_revenue' in summary


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
