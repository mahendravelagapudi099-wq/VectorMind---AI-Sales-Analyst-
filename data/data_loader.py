"""
Data Loader Module
Handles loading and normalization of sales data from multiple sources
"""

import pandas as pd
import sqlite3
from pathlib import Path
from typing import Union, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataLoader:
    """Load and normalize sales data from various formats"""
    
    SUPPORTED_FORMATS = ['.json', '.csv', '.parquet', '.db', '.sqlite']
    
    def __init__(self):
        self.data: Optional[pd.DataFrame] = None
        
    def load(self, file_path: Union[str, Path]) -> pd.DataFrame:
        """
        Load data from file based on extension
        
        Args:
            file_path: Path to data file
            
        Returns:
            Loaded DataFrame
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        extension = file_path.suffix.lower()
        
        if extension not in self.SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported format: {extension}. Supported: {self.SUPPORTED_FORMATS}")
        
        logger.info(f"Loading data from {file_path}")
        
        if extension == '.json':
            self.data = pd.read_json(file_path)
        elif extension == '.csv':
            self.data = pd.read_csv(file_path)
        elif extension == '.parquet':
            self.data = pd.read_parquet(file_path)
        elif extension in ['.db', '.sqlite']:
            self.data = self._load_sqlite(file_path)
        
        logger.info(f"Loaded {len(self.data)} records")
        return self.normalize()
    
    def _load_sqlite(self, db_path: Path) -> pd.DataFrame:
        """Load data from SQLite database"""
        conn = sqlite3.connect(db_path)
        # Assume main table is 'sales'
        df = pd.read_sql_query("SELECT * FROM sales", conn)
        conn.close()
        return df
    
    def normalize(self) -> pd.DataFrame:
        """
        Normalize data to standard format:
        - date -> datetime
        - revenue -> float
        - units -> int
        - Handle missing values
        """
        if self.data is None:
            raise ValueError("No data loaded. Call load() first.")
        
        df = self.data.copy()
        
        # Normalize date column
        date_candidates = ['date', 'order date', 'order_date', 'transaction date', 'transaction_date', 'time', 'timestamp']
        self._map_column(df, date_candidates, 'date')
        
        # Normalize revenue column
        revenue_candidates = ['revenue', 'sales', 'sales amount', 'amount', 'total', 'price', 'value', 'total sales']
        self._map_column(df, revenue_candidates, 'revenue')
        
        # Normalize units column
        units_candidates = ['units', 'quantity', 'qty', 'count', 'volume']
        self._map_column(df, units_candidates, 'units')
        
        # Normalize region column
        region_candidates = ['region', 'location', 'area', 'zone', 'territory', 'state', 'country', 'ship-state', 'ship-city', 'shipping state', 'shipping city', 'ship state', 'ship city']
        self._map_column(df, region_candidates, 'region')
        
        # Normalize product column
        product_candidates = ['product', 'item', 'product name', 'product_name', 'sku', 'description']
        self._map_column(df, product_candidates, 'product')
        
        # Fill missing values
        if 'revenue' in df.columns:
            df['revenue'] = pd.to_numeric(df['revenue'], errors='coerce').fillna(0)
        if 'units' in df.columns:
            df['units'] = pd.to_numeric(df['units'], errors='coerce').fillna(0).astype('Int64')
        if 'region' in df.columns:
            df['region'] = df['region'].fillna('Unknown').astype(str)
        if 'product' in df.columns:
            df['product'] = df['product'].fillna('Unknown').astype(str)
            
        # Sort by date
        if 'date' in df.columns:
            df.sort_values('date', inplace=True)
            df.reset_index(drop=True, inplace=True)
        
        logger.info("Data normalized successfully")
        logger.info(f"Columns: {list(df.columns)}")
        
        self.data = df
        return df

    def _map_column(self, df: pd.DataFrame, candidates: list, target: str):
        """Helper to map columns case-insensitively"""
        if target in df.columns:
            return # Already exists
            
        columns_lower = {col.lower().strip(): col for col in df.columns}
        
        for candidate in candidates:
            if candidate in columns_lower:
                original_col = columns_lower[candidate]
                df[target] = df[original_col]
                logger.info(f"Mapped column '{original_col}' to '{target}'")
                break
    
    def get_summary(self) -> dict:
        """Get summary statistics of loaded data"""
        if self.data is None:
            return {}
        
        summary = {
            'total_records': len(self.data),
            'date_range': (
                self.data['date'].min() if 'date' in self.data.columns else None,
                self.data['date'].max() if 'date' in self.data.columns else None
            ),
            'total_revenue': self.data['revenue'].sum() if 'revenue' in self.data.columns else 0,
            'total_units': self.data['units'].sum() if 'units' in self.data.columns else 0,
            'unique_regions': self.data['region'].nunique() if 'region' in self.data.columns else 0,
            'unique_products': self.data['product'].nunique() if 'product' in self.data.columns else 0,
        }
        
        return summary


# Example usage
if __name__ == "__main__":
    loader = DataLoader()
    # df = loader.load("sample_sales.csv")
    # print(loader.get_summary())
